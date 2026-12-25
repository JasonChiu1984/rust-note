"""Run from any directory with Python 3.11+, Go 1.24 and Cargo 1.90."""
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def command(i, lang):
    key = f"s{i:02}"
    if lang == "Python":
        return [sys.executable, f"{key}/main.py"]
    if lang == "Go":
        action = ["test", "-count=1", "-v"] if i >= 50 else ["run"]
        return ["go", *action, f"./{key}"]
    action = ["test", "--locked", "--test"] if i >= 50 else [
        "run", "--quiet", "--locked", "--example"
    ]
    return ["cargo", *action, key]


def check(i, lang, expected):
    result = subprocess.run(command(i, lang), cwd=ROOT, capture_output=True,
                            text=True, encoding="utf-8", timeout=180)
    if result.returncode:
        raise SystemExit(result.stderr + result.stdout)
    if i < 50:
        if result.stdout != expected + "\n":
            raise SystemExit(f"{lang} {i}: expected {expected!r}, got {result.stdout!r}")
        return
    n = i - 49
    report = result.stdout + result.stderr
    patterns = {
        "Python": [rf"Ran {n} tests? in ", r"^OK$"],
        "Go": [r"^PASS$"],
        "Rust": [rf"test result: ok\. {n} passed; 0 failed; 0 ignored;"],
    }
    ok = all(re.search(p, report, re.M) for p in patterns[lang])
    if lang == "Go":
        ok = ok and len(re.findall(r"^--- PASS: Test", report, re.M)) == n
        ok = ok and "--- SKIP:" not in report
    if not ok:
        raise SystemExit(f"{lang} {i}: unexpected test count or skipped case\n{report}")


def main():
    answers = json.loads((ROOT / "expected.json").read_text(encoding="utf-8"))
    if len(answers) != 51:
        raise SystemExit("expected 51 cases")
    for i, answer in enumerate(answers, 1):
        for lang in ("Python", "Go", "Rust"):
            check(i, lang, answer)
        print(f"{i:02}  Python OK  Go OK  Rust OK", flush=True)
    print("153/153 OK")


if __name__ == "__main__":
    main()
