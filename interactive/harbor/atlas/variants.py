"""Run controlled mutations only in a temporary copy of each file."""
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from verify import ROOT, command

LANGUAGES = ("Python", "Go", "Rust")


def source(i, lang):
    stem = f"s{i:02}"
    return {
        "Python": f"{stem}/main.py",
        "Go": f"{stem}/" + ("main_test.go" if i >= 50 else "main.go"),
        "Rust": ("tests/" if i >= 50 else "examples/") + stem + ".rs",
    }[lang]


def check_variant(folder, case, j):
    i = case["group"]
    lang = LANGUAGES[j]
    path = source(i, lang)
    old, new = case["patch"][j]
    content = (ROOT / path).read_text(encoding="utf-8")
    if content.count(old) != 1:
        raise SystemExit(f"{path}: expected one occurrence of {old!r}")
    (folder / path).write_text(content.replace(old, new), encoding="utf-8")
    result = subprocess.run(command(i, lang), cwd=folder, capture_output=True,
                            text=True, encoding="utf-8", timeout=180,
                            env={**os.environ, "CARGO_TARGET_DIR": str(folder / "target")})
    if i >= 50:
        markers = (["FAIL: test_remaining ", "--- FAIL: TestRemaining ", "test remaining ... FAILED"]
                   if i == 50 else
                   ["FAIL: test_add ", "--- FAIL: TestAdd ", "test addition ... FAILED"])
        report = result.stdout + result.stderr
        ok = result.returncode != 0 and markers[j] in report
        if i == 50:
            reason = [r"7 != 8", r"got 7, want 8", r"left:\s*7\s+right:\s*8"][j]
            ok = ok and re.search(reason, report)
        if i == 51:
            zero, summary = [
                (r"^test_zero .* \.\.\. ok$", r"^FAILED \(failures=1\)$"),
                (r"^--- PASS: TestZero ", r"^--- FAIL: Test"),
                (r"^test zero \.\.\. ok$", r"^test result: FAILED\. 1 passed; 1 failed; 0 ignored;"),
            ][j]
            ok = (ok and re.search(zero, report, re.M)
                  and len(re.findall(summary, report, re.M)) == 1)

    else:
        expected = case["expected"]
        if isinstance(expected, list):
            expected = expected[j]
        ok = result.returncode == 0 and result.stdout == expected + "\n"
    if not ok:
        raise SystemExit(f"{path}: {case['title']}\n{result.stdout}\n{result.stderr}")


def main():
    cases = json.loads((ROOT / "variants.json").read_text(encoding="utf-8"))
    if {case["group"] for case in cases} != set(range(1, 52)):
        raise SystemExit("not all topics covered")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for file in ("Cargo.lock", "Cargo.toml", "go.mod", "rust-toolchain.toml", "zone.txt"):
            shutil.copyfile(ROOT / file, folder / file)
        (folder / "other.txt").write_bytes("A區\n".encode("utf-8"))
        for name in ("tests", "examples"):
            (folder / name).mkdir()
        for case in cases:
            i = case["group"]
            (folder / f"s{i:02}").mkdir(exist_ok=True)
            for j in range(3):
                check_variant(folder, case, j)
            print(f"{i:02}  {case['title']}  x3 OK", flush=True)
    print(f"{len(cases) * 3} variant checks OK")


if __name__ == "__main__":
    main()
