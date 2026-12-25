"""在專案根目錄執行。以獨立預期值檢查每一種語言，任何差異均以非零碼結束。"""
import itertools
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)


def cases():
    pairs = [
        ("A,1", "OK A 1"), ("x_Y-2,1000000", "OK x_Y-2 1000000"),
        ("B,42", "OK B 42"), ("Z" * 48 + ",7", "OK " + "Z" * 48 + " 7"),
    ]
    for err, rows in {
        "shape": ["", "A", "a,1,2", ",,", "茶", "A，2"],
        "sku": [",1", "A ,4", "茶,2", "Z" * 49 + ",2", "A.,1", "é,0"],
        "qty": ["A,", "A,0", "A,01", "A,+1", "A,-1", "A, 1", "A,１",
                "A,1000001", "A,1_0", "A,3.0", "A,2 ", "A," + "9" * 4094],
    }.items():
        pairs.extend((row, "ERR " + err) for row in rows)
    # 錯誤後再送成功列，檢查單行失敗不會中止後續匯入。
    pairs.append(pairs.pop(2))
    yield "parse", pairs
    yield "batch", [
        (f"{a} {b}", f"OK {10-a} {5-b}" if 1 <= a <= 10 and 1 <= b <= 5
         else "NO 10 5")
        for a, b in itertools.product(range(13), repeat=2)
    ]
    yield "queue", list(zip("304391", [
        "OK 7", "NO 7", "OK 3", "OK 0", "NO 0", "NO 0"
    ], strict=True))
    yield "queue", [("1", f"OK {n}") for n in range(9, -1, -1)] + [("1", "NO 0")] * 54
    yield "queue", [("3", "OK 7"), ("8", "NO 7"), ("7", "OK 0")]
    yield "queue", [("11", "NO 10"), ("10", "OK 0")]
    yield "queue", []


def check(command, pairs):
    raw = "".join(row + "\n" for row, _ in pairs)
    result = subprocess.run(command, input=raw, encoding="utf-8", stdout=subprocess.PIPE,
                            check=True, timeout=15)
    actual = result.stdout.splitlines()
    if len(actual) != len(pairs):
        raise SystemExit(f"{command}: {len(actual)} rows != {len(pairs)}")
    for i, ((row, expected), got) in enumerate(zip(pairs, actual, strict=True), 1):
        if got != expected:
            raise SystemExit(f"{command} #{i} {row!r}: {got!r} != {expected!r}")


with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["cargo", "build", "--locked", "--examples"], check=True)
    seen = set()
    for name, pairs in cases():
        binary = str(Path(tmp) / (name + ".exe"))
        if name not in seen:
            subprocess.run(["go", "build", "-o", binary, f"migration/{name}/main.go"],
                           check=True)
            seen.add(name)
        for cmd in ([sys.executable, f"migration/{name}.py"], [binary],
                    ["cargo", "run", "--locked", "--quiet", "--example", f"port_{name}"]):
            check(cmd, pairs)
        print(f"{name}: {len(pairs)} rows x 3 OK")
