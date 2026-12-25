"""獨立推導邊界預期值，完整巡覽 12 個模組。請在 Linux 或 WSL 執行。"""
import sys
from verify import ROOT, build_rust, KEYS, load_cases
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import tempfile

def permits(ops):
    assert 1 <= len(ops) <= 32 and set(ops) <= set("ar")
    free = 8
    result = ""
    for op in ops:
        if op == "a":
            result += "A" if free else "B"
            free = max(0, free - 1)
        else:
            result += "R" if free < 8 else "E"
            free = min(8, free + 1)
    return result


def receipt(key, qty):
    if not qty:
        return "invalid 2 2"
    if key == "n":
        return f"ok {2 + qty} 3"
    return "ok 2 2" if qty == 5 else "reused 2 2"


def cli():
    result = {cmd: cmd for cmd in ("audit", "sweep", "upgrade")}
    for cmd in ("sweep,2", "audit,", "upgrade,0", "Audit", "serve", "?", "x" * 64):
        result[cmd] = "usage"
    for cmd in ("snapshot", "committed"):
        result[cmd] = "usage"
        for token, value in {
            "003": "3", "+12": "12", "-1": "-1", "0": "0", "-0": "0", "+00": "0",
            "-00042": "-42", "9223372036854775807": "9223372036854775807",
            "-9223372036854775808": "-9223372036854775808",
            "0" * (62 - len(cmd)) + "7": "7",
        }.items():
            result[f"{cmd},{token}"] = f"{cmd} {value}"
        for token in ("", "+", "-", " 1", "1 ", "1_0", "0x10", "1.0", "++1",
                      "9223372036854775808", "-9223372036854775809", "no,extra",
                      "9" * (63 - len(cmd))):
            result[f"{cmd},{token}"] = "sequence"
        for tail in ("1,", "1,extra", "-1,2,3"):
            result[f"{cmd},{tail}"] = "usage"
    assert all(s.isascii() and 1 <= len(s) <= 64 for s in result)
    return result


def plans():
    times = {
        (action, early): value for action, early, value in (
            ("confirm", True, "Confirmed"), ("confirm", False, "Conflict"),
            ("expire", True, "Conflict"), ("expire", False, "Expired"),
        )
    }
    stock = [-1, 0, 1, 2, 3, 4, 9, 10, 99, 100, 10000, 500000000,
             *range(999999990, 1000000001)]
    ends = [0, 1, 2, 2, 4, 4, 6, 6, 6, 6]
    held = [0, 0, 0, 3, 4, 1, 0, 0, 0, 0]
    ops = {"ar", "r", "aarrr", "a" * 8, "a" * 9, "a" * 9 + "ra",
           "a" * 32, "r" * 32, "ar" * 16, "ra" * 16, ("a" * 8 + "r" * 8) * 2}
    for n in range(1, 11):
        ops.update(("a" * n, "r" * n, "a" * n + "r" * (n + 1) + "a" * 10,
                    "r" * n + "a" * 10 + "ra" * 6, "a" * 10 + "r" * n + "a" * 10))
    codes = {1, 5, 6, 11, 262, 517, 2067, 65535}
    # Exercise each possible low byte and both busy codes at selected upper bytes.
    codes.update(range(256, 512))
    codes.update(256 * hi + lo for hi in (0, 2, 3, 127, 128, 254, 255) for lo in range(4, 8))
    return {
        "m01": {str(n): f"{n} {min(n, 2)}" for n in range(100)},
        "m02": {f"{act}@{n}": times[act, n < 160]
                for act in ("confirm", "expire") for n in range(100, 1000)},
        "m03": {str(n): "accept" if 0 <= n <= 999999997 else "reject" for n in stock},
        "m04": {str(n): "1 1" if n <= 5 else "0 0" for n in range(1, 10)},
        "m05": {f"{k}{n}": receipt(k, n) for k in "rn" for n in range(10)},
        "m06": {str(n): f"held 2 {4 - n}" if n <= 4 else "shortage 5 4" for n in range(1, 10)},
        "m07": {str(n): f"{e} {held[n]} {held[e]}" for n, e in enumerate(ends)},
        "m08": {s: permits(s) for s in sorted(ops)},
        "m09": {str(n): "503 busy" if n % 256 in (5, 6) else "500 internal failure"
                for n in sorted(codes)},
        "m10": cli(),
        "m11": {str(n): str(n) for n in range(1000)},
        "m12": {str(n): "balanced" if n == 10 else "A" for n in range(1, 100)},
    }


def check(key, arg, expected, commands, env):
    errors = []
    for lang, argv in commands.items():
        try:
            run = subprocess.run([*argv, arg], cwd=ROOT, env=env, timeout=10, capture_output=True)
        except subprocess.TimeoutExpired:
            errors.append(f"{key} {lang} {arg!r} timeout")
            continue
        if run.returncode != 0 or run.stdout != (expected + "\n").encode():
            errors.append(f"{key} {lang} {arg!r} expected={expected!r} got={run.stdout!r} "
                          f"code={run.returncode} stderr={run.stderr[:400]!r}")
    return errors


def main():
    if not __debug__ or sys.version_info < (3, 12):
        raise SystemExit("請使用 Python 3.12 以上，並關閉 -O 最佳化")
    original = load_cases()
    bins = build_rust(KEYS)
    tests = plans()
    assert tests.keys() == original.keys()
    assert [len(tests[k]) for k in KEYS] == [100, 1800, 23, 9, 20, 9, 10, 58, 288, 64, 1000, 99]
    total = fresh = passed = failed = 0
    with tempfile.TemporaryDirectory() as temp, ThreadPoolExecutor(max_workers=3) as pool:
        env = dict(os.environ, TMPDIR=temp, HARBOR_DB=f"{temp}/unused.db", PYTHONDONTWRITEBYTECODE="1")
        for key, samples in tests.items():
            known = {arg for arg, _, _ in original[key]}
            for arg, expected, _ in original[key]:
                assert samples[arg] == expected, (key, arg, samples[arg], expected)
            added = len(samples.keys() - known)
            assert added >= 3
            go = Path(temp) / key
            subprocess.run(["go", "build", "-buildvcs=false", "-mod=readonly", "-o", go, "./"+key],
                           cwd=ROOT, env=env, check=True, timeout=600)
            commands = {"Python": [sys.executable, key + "/main.py"], "Go": [go], "Rust": [bins[key]]}
            futures = [pool.submit(check, key, arg, expected, commands, env)
                       for arg, expected in samples.items()]
            errors = [error for f in futures for error in f.result()]
            for error in errors[:10]:
                print(error)
            count = len(samples)
            ok = sum(not f.result() for f in futures)
            print(f"{key}  {ok}/{count} inputs passed ({added} new)  "
                  f"{count*3-len(errors)}/{count*3} process checks passed", flush=True)
            total += count
            passed += ok
            fresh += added
            failed += len(errors)
        assert not Path(env["HARBOR_DB"]).exists()
    print(f"Total  {passed}/{total} inputs passed ({fresh} new, {total-fresh} existing)  "
          f"{total*3-failed}/{total*3} process checks passed  failures={failed}")
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())
