"""在獨立程序中比對課本指定的輸入。Python 3.12+。"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
KEYS = [f"m{i:02}" for i in range(1, 13)]


def build_rust(keys):
    cmd = ["cargo", "build", "--locked", "--message-format=json-render-diagnostics"]
    for key in keys:
        cmd.extend(["--bin", key])
    build = subprocess.run(cmd, cwd=ROOT, check=True, stdout=subprocess.PIPE, timeout=900)
    bins = {}
    for row in build.stdout.splitlines():
        item = json.loads(row)
        if item["reason"] == "compiler-artifact" and item["executable"]:
            bins[item["target"]["name"]] = item["executable"]
    if not set(keys).issubset(bins):
        raise SystemExit("Cargo 未回傳所有要求的執行檔路徑")
    return bins


def verify(key, cases, binary, work):
    go = str(work / (key + ".exe"))
    subprocess.run(["go", "build", "-buildvcs=false", "-mod=readonly", "-o", go, "./" + key],
                   cwd=ROOT, timeout=900, check=True)
    programs = {"Python": [sys.executable, key + "/main.py"], "Go": [go], "Rust": [binary]}
    for arg, answer, _ in cases:
        if "\n" in answer or "\r" in answer:
            raise SystemExit("預期答案必須是單行")
        for lang, cmd in programs.items():
            out = subprocess.run([*cmd, arg], cwd=ROOT, capture_output=True, timeout=20)
            if out.returncode or out.stdout != (answer + "\n").encode("utf-8"):
                raise SystemExit(f"{key} {lang} {arg!r} 預期 {answer!r}，實得 {out.stdout!r}，"
                                 f"退出碼 {out.returncode}\n{out.stderr.decode(errors='replace')}")
        print(f"{key}  {arg:<32}  {answer:<25}  Python Go Rust OK", flush=True)


def main():
    parser = argparse.ArgumentParser(description="在 modules 比對全部實驗或指定一組，例如 m06")
    parser.add_argument("module", choices=KEYS, nargs="?")
    keys = [parser.parse_args().module] if len(sys.argv) > 1 else KEYS
    if sys.version_info < (3, 12):
        raise SystemExit("需要 Python 3.12 以上，m06 使用 autocommit 參數")
    cases = load_cases()
    bins = build_rust(keys)
    with tempfile.TemporaryDirectory() as tmp:
        for key in keys:
            verify(key, cases[key], bins[key], Path(tmp))
    count = sum(len(cases[k]) for k in keys)
    print(f"{len(keys)} modules / {count} cases / {count * 3} checks OK")


def unique_object(pairs):
    """在字典形成前拒絕重複鍵，避免後面的模組靜默覆蓋前面一組。"""
    result = {}
    for key, value in pairs:
        if key in result:
            raise SystemExit(f"cases.json 含重複鍵 {key!r}")
        result[key] = value
    return result


def load_cases():
    cases = json.loads(
        (ROOT / "cases.json").read_text(encoding="utf-8"),
        object_pairs_hook=unique_object,
    )
    if not isinstance(cases, dict) or set(cases) != set(KEYS):
        raise SystemExit("cases.json 必須包含 m01 到 m12")
    sizes = [4, 6, 4, 4, 6, 5, 7, 6, 6, 10, 4, 4]
    for key, count in zip(KEYS, sizes, strict=True):
        group = cases[key]
        if not isinstance(group, list) or len(group) != count:
            raise SystemExit(f"{key} 必須有 {count} 筆測資")
        for row in group:
            if not isinstance(row, list) or len(row) != 3:
                raise SystemExit(f"{key} 每筆測資必須是三欄陣列")
            if not all(isinstance(t, str) and t.strip() for t in row):
                raise SystemExit(f"{key} 參數、答案與解說均須為非空字串")
            if any(c in t for t in row for c in ("\n", "\r", "\0")):
                raise SystemExit(f"{key} 每欄須為單行文字且不可含 NUL")
        if len({arg for arg, _, _ in group}) != count:
            raise SystemExit(f"{key} 必須有 {count} 個不同的輸入")
    return cases


if __name__ == "__main__":
    main()
