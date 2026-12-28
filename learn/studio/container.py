"""Only run as the entry point of the disposable, offline image."""

import json
import os
import shutil
import socket
import subprocess as sp
import sys
import time
from pathlib import Path


def run(argv, cwd=".", text=""):
    print("$", *argv, file=sys.stderr, flush=True)
    rc = sp.run(argv, cwd=cwd, input=text.encode(), check=False).returncode
    if rc:
        raise SystemExit(rc)


def http_demo(test):
    run(["cargo", "build", "--locked", "--bin", "harbor"])
    server = sp.Popen([Path(os.environ["CARGO_TARGET_DIR"]) / "debug/harbor"])
    try:
        for _ in range(100):
            try:
                with socket.create_connection(("127.0.0.1", 3100), timeout=0.25):
                    break
            except OSError:
                if server.poll() is not None:
                    raise RuntimeError("Harbor 已結束")
                time.sleep(0.1)
        else:
            raise TimeoutError("Harbor 啟動逾時")
        run(["python3", "tests/demo_check.py"] if test else ["sh", "demo.sh"])
    finally:
        server.terminate()
        server.wait(timeout=5)


def lesson_paths():
    paths = json.loads(Path("/runner/paths.json").read_text())
    if "HARBOR_ONLINE" in os.environ:
        for n in range(1, 6):
            for lang in ("py", "go", "rs"):
                paths[f"l{n:02}{lang}"] = f"labs/l{n:02}.{lang}"
    return paths


def main():
    request = json.load(sys.stdin)
    paths = lesson_paths()
    key = request["key"]
    path = Path(paths[key])
    path.parent.mkdir(exist_ok=True)
    # Preserve mtimes of unmodified sources. Cargo can reuse the prebuilt
    # artifacts. Edits use a per-job target so restoring the original cannot
    # accidentally execute a newer binary compiled from an old edit.
    original = path.is_file() and path.read_text() == request["code"]
    if not original:
        if "HARBOR_ONLINE" in os.environ and (
            path.suffix in {".rs", ".toml", ".sql", ".sh"} or key in {"c41", "c45"}
        ):
            target = Path(os.environ["TMPDIR"]) / "target"
            shutil.copytree(os.environ["CARGO_TARGET_DIR"], target, symlinks=True)
            os.environ["CARGO_TARGET_DIR"] = str(target)
        path.write_text(request["code"])
    if key.startswith(("s44", "s45")):
        Path("atlas/other.txt").write_text("A區\n")
    lang = path.suffix
    stdin = request.get("stdin", "")
    if key[0] == "s":
        lesson = key[:3]
        test = int(lesson[1:]) >= 50
        if lang == ".go":
            cmd = (
                ["go", "test", "-count=1", "-v", "./" + lesson]
                if test
                else ["go", "run", "./" + lesson]
            )
        elif lang == ".rs":
            cmd = (
                ["cargo", "test", "--locked", "--test", lesson]
                if test
                else ["cargo", "run", "--locked", "--quiet", "--example", lesson]
            )
        else:
            cmd = ["python3", str(path.relative_to("atlas"))]
        run(cmd, "atlas", stdin)
    elif key[0] == "m" and len(key) > 3:
        lesson = key[:3]
        cmd = {
            ".rs": ["cargo", "run", "--locked", "--quiet", "--bin", lesson, "--"],
            ".go": ["go", "run", "-mod=readonly", "./" + lesson],
            ".py": ["python3", lesson + "/main.py"],
        }[lang]
        # An unchanged module can skip CGO linking. The process, arguments,
        # database and output are new for every request.
        binary = Path("/home/student/lessons") / lesson
        if (
            lang == ".go"
            and original
            and "HARBOR_ONLINE" in os.environ
            and binary.is_file()
        ):
            cmd = [str(binary)]
        run(cmd + [request.get("arg", "")], "modules", stdin)
    elif key in {"c42", "m07", "m11", "m12"} and "HARBOR_ONLINE" in os.environ:
        # Match the same nine integrity tests served by Rust Playground,
        # including native thread contention and SQLite locking.
        run(["cargo", "test", "--locked", "--test", "integrity"])
    elif key in ("c26", "c45"):
        http_demo(key == "c45")
    elif path.parent.name == "labs" and lang == ".rs":
        run(["cargo", "run", "--quiet", "--locked", "--bin", path.stem], "labs", stdin)
    elif path.name == "verify.sh":
        run(["sh", "verify.sh"])
    elif lang == ".py":
        if key == "c41" and "HARBOR_ONLINE" in os.environ:
            # This verifier builds three throw-away Go commands, none of
            # which is debugged with DWARF. Keep symbols and panic locations.
            os.environ["GOFLAGS"] = "-ldflags=-w"
        run(["python3", str(path)], text=stdin)
    elif lang == ".go":
        run(["go", "run", str(path)], text=stdin)
    elif path.parent.name == "examples":
        run(["cargo", "run", "--quiet", "--locked", "--example", path.stem], text=stdin)
    elif path.parent.name == "tests":
        run(["cargo", "test", "--locked", "--test", path.stem])
    elif not original and lang == ".rs" and "HARBOR_ONLINE" in os.environ:
        # Cargo's default selection also links all 17 standalone examples.
        # While editing the library, run the same unit, integration and doc
        # suites without linking those unrelated executables. c30 checks all.
        run(["cargo", "test", "--locked", "--lib", "--bins", "--tests"])
        run(["cargo", "test", "--locked", "--doc"])
    else:
        run(["cargo", "test", "--locked"])


if __name__ == "__main__":
    main()
