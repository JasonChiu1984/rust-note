"""Stage textbook sources, then cross-compile unmodified lessons for browsers."""

import csv
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BOOK = ROOT / "interactive/harbor"
CATALOG = (HERE.parent / "catalog.js").read_text()
ITEMS = json.loads(CATALOG.split("=", 1)[1][:-2])["items"]
NATIVE = {"c42", "m07", "m11", "m12"}
CORE = {"c17", "c18", "c19", "c20", "m03", "m05", "m06"}
TARGETS = {
    r["key"]: r["engine"]
    for r in csv.DictReader((HERE.parent / "timings.csv").open())
    if float(r["final_binder_seconds"] or r["round2_seconds"])
    >= float(r["previous_seconds"])
}
assert len(TARGETS) == 97
WORK = Path(os.environ["BUILD_DIR"]).resolve()
WORK.mkdir(parents=True, exist_ok=True)
OUT = HERE / "bin"
OUT.mkdir(exist_ok=True)


def run(*cmd):
    subprocess.run(cmd, cwd=WORK, check=True)


def put(name, text):
    p = WORK / name
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_text() != text:
        p.write_text(text)


def rust():
    put("Cargo.toml", (HERE / "Cargo.toml").read_text())
    if (HERE / "Cargo.lock").exists():
        put("Cargo.lock", (HERE / "Cargo.lock").read_text())
    for name in [
        "db.rs",
        "domain.rs",
        "orders.rs",
        "history.rs",
        "stock.rs",
        "schema.sql",
        "audit.sql",
        "v2.sql",
    ]:
        put("src/" + name, (BOOK / "src" / name).read_text())
    put(
        "src/lib.rs",
        (BOOK / "src/lib.rs")
        .read_text()
        .replace("pub mod api;", "")
        .replace("pub mod runtime;", ""),
    )
    put(
        "tests/business.rs",
        "#[test]".join((BOOK / "tests/business.rs").read_text().split("#[test]")[:7])
        .replace("use std::sync::{Arc, Barrier};", "")
        .replace("tempfile::tempdir()", 'tempfile::tempdir_in("/tmp")'),
    )
    for k, v in TARGETS.items():
        if v != "rs" or k in CORE | NATIVE:
            continue
        folder = "tests" if k == "s51rs" else "src/bin"
        put(
            f"{folder}/{k}.rs",
            ITEMS[k]["code"].replace(
                "tempfile::tempdir()", 'tempfile::tempdir_in("/tmp")'
            ),
        )
    sdk = Path(os.environ["WASI_SDK_PATH"]).resolve()
    os.environ.update(
        CC_wasm32_wasip1=str(sdk / "bin/clang"),
        AR_wasm32_wasip1=str(sdk / "bin/llvm-ar"),
        CARGO_TARGET_WASM32_WASIP1_RUSTFLAGS=f"-Lnative={sdk}/share/wasi-sysroot/lib/wasm32-wasi -lwasi-emulated-getpid -lwasi-emulated-signal -lwasi-emulated-mman -lwasi-emulated-process-clocks",
    )
    if not (HERE / "Cargo.lock").exists():
        run("cargo", "generate-lockfile")
        shutil.copy(WORK / "Cargo.lock", HERE / "Cargo.lock")
    run(
        "cargo",
        "build",
        "--locked",
        "--release",
        "--target",
        "wasm32-wasip1",
        "--bins",
        "--test",
        "business",
        "--test",
        "s51rs",
    )


if __name__ == "__main__" and "rust" in sys.argv:
    rust()


def go():
    os.environ.update(GOOS="wasip1", GOARCH="wasm", CGO_ENABLED="0")
    put("go.mod", "module class.example/lessons\n\ngo 1.24\n")
    imports = []
    cases = []
    for k, v in TARGETS.items():
        if v != "go":
            continue
        src = ITEMS[k]["code"]
        if k in {"s50go", "s51go"}:
            put("gotests/" + k + "_test.go", src)
        else:
            assert src.count("func main()") == 1 and "func init()" not in src
            put(
                f"{k}/main.go",
                src.replace("package main", "package " + k, 1).replace(
                    "func main()", "func Run()", 1
                ),
            )
            imports.append(f'"class.example/lessons/{k}"')
            cases.append(f'case "{k}":{k}.Run()')
    put(
        "dispatch/main.go",
        'package main\nimport(\n"os"\n'
        + "\n".join(imports)
        + "\n)\nfunc main(){ key:=os.Args[1]; os.Args=append(os.Args[:1],os.Args[2:]...); switch key {\n"
        + "\n".join(cases)
        + '\ndefault: panic("unknown lesson")}}',
    )
    run(
        "go",
        "build",
        "-buildvcs=false",
        "-trimpath",
        "-ldflags=-s -w",
        "-o",
        "go.wasm",
        "./dispatch",
    )
    run(
        "go",
        "test",
        "-c",
        "-buildvcs=false",
        "-trimpath",
        "-ldflags=-s -w",
        "-o",
        "gotests.wasm",
        "./gotests",
    )


if __name__ == "__main__" and "go" in sys.argv:
    go()


def publish():
    release = Path(os.environ["CARGO_TARGET_DIR"]) / "wasm32-wasip1/release"
    manifest = {}
    saved = {}
    for key, language in TARGETS.items():
        kind = key
        if key in NATIVE:
            kind = "native"
        elif key in CORE:
            kind = "business"
        elif language == "go":
            kind = "gotests" if key in ("s50go", "s51go") else "go"
        elif language == "py":
            kind = "python"
        if kind not in saved and kind not in {"python", "native"}:
            if kind in {"business", "s51rs"}:
                (binary,) = (release / "deps").glob(kind + "-*.wasm")
            elif language == "go":
                binary = WORK / (kind + ".wasm")
            else:
                binary = release / (key + ".wasm")
            data = binary.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            (OUT / (digest + ".gz")).write_bytes(
                gzip.compress(data, compresslevel=9, mtime=0)
            )
            saved[kind] = digest
        manifest[key] = [kind, hashlib.sha256(ITEMS[key]["code"].encode()).hexdigest()]
    data = {
        "entries": manifest,
        "binaries": saved,
        "catalog": hashlib.sha256(CATALOG.encode()).hexdigest(),
    }
    (HERE / "manifest.js").write_text(
        "const fastLessons=" + json.dumps(data, indent=2) + ";\n"
    )
    print(len(manifest), "lessons,", len(saved), "distinct binaries")


if __name__ == "__main__" and "publish" in sys.argv:
    publish()
