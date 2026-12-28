"""Check recorded browser output. Pass retest logs after the initial ones."""

import argparse
import json
import re
from pathlib import Path

from audit import HERE, ITEMS, versions
from check_variants import CASES, test_result

ATLAS = json.loads(
    (HERE.parents[1] / "interactive/harbor/atlas/expected.json").read_text()
)
BASICS = [
    "Some(1000)",
    "TEA-01 × 3",
    "[4, 4]",
    "北區 → TEA",
    "Ok(Open(5))",
    "Ok(8)",
    '[("A", 7)]',
    "[2, 3]",
    "[4, 5]",
    "left=1 sold=4",
    "total=10",
    "3 → true\n4 → false",
    '{"sku":"A","qty":0}',
    "15",
]
MIGRATION = [
    "OK A 3\nERR qty\nERR sku",
    "OK 7 4\nNO 10 5",
    "OK 7\nNO 7\nOK 3\nOK 0\nNO 0\nNO 0",
]
LABS = [
    "/articles/stock\n/articles/rust",
    "2025-01-06  Δ 1.96%  MA3 102.00",
    "3 h  21.2–23.1 °C  1.7 mm",
    "25.3 °C",
    "RX 65536  TX 65536  MaxMessage 0  MaxChunk 0",
]


def target(k):
    v = ITEMS[k]
    if v.get("cases"):
        return v["cases"][0][1]
    if v.get("field"):
        return LABS[int(k[1:3]) - 1]
    if k.startswith("s") and not v.get("tests"):
        return ATLAS[int(k[1:3]) - 1]
    if k.startswith("c"):
        i = int(k[1:])
        if i <= 14:
            return BASICS[i - 1]
        if 32 <= i <= 40:
            return MIGRATION[(i - 32) // 3]
    return None


def check_success(k, phase, row):
    v = ITEMS[k]
    out = row["out"]
    log = out + "\n" + row["err"]
    edit = phase == "edit"
    mark = "check_" + k
    assert row["status"].startswith("執行成功"), row["status"]
    if edit and v["lang"] not in ("sql", "toml"):
        assert mark in log, "missing edit marker"
        out = out.replace(mark + "\n", "", 1)
    expected = target(k)
    if expected is not None:
        assert out == expected + "\n", (out[:200], expected)
        return expected
    if k in ["c26", "c30", "c41", "c45", "l04net", "l05net"]:
        markers = {
            "c26": ['"kind":"confirmed"', '"sku":"A"', '"sku":"B"'],
            "c30": ["14 passed", "9 passed", "e14 → 15"],
            "c41": [
                "parse: 28 rows",
                "batch: 169 rows",
                "queue: 64 rows",
                "queue: 0 rows x 3 OK",
            ],
            "c45": ["HTTP demo OK"],
            "l04net": ["00 07 00 00 00 05 01 03 02 00 fd", "25.3 °C"],
            "l05net": ["Good 25.3 °C", "SourceTimestamp"],
        }[k]
        assert all(m in out for m in markers), out[:160]
        return " · ".join(markers)
    if k.startswith("s"):
        count = int(ATLAS[int(k[1:3]) - 1][-1])
        if v["lang"] == "py":
            assert f"Ran {count} test" in log and "OK" in log
        elif v["lang"] == "go":
            assert log.count("--- PASS:") == count
        else:
            count += int(edit)
            assert f"test result: ok. {count} passed;" in log
        return f"{count} tests"
    if k in ("c27", "c28", "c29"):
        count = {"c27": 14, "c28": 6, "c29": 3}[k]
    elif v.get("cloud"):
        count = 33
    elif k in ("c22", "c42", "c43", "c44", "m07", "m11", "m12"):
        count = 9
    else:
        count = 6
    count += int(edit and v["lang"] == "rs")
    observed = sum(
        map(int, re.findall(r"test result: ok\. (\d+) passed; 0 failed;", out))
    )
    assert count == observed, (count, observed)
    return f"{count} tests"


def check_error(k, row):
    lang = ITEMS[k]["lang"]
    assert row["status"] == "執行失敗", row["status"]
    err = row["err"] + "\n" + row["out"]
    expected, tip, token = {
        "go": ("undefined: missingAuditInput", "名稱尚未定義", "missingAuditInput"),
        "py": ("NameError", "名稱尚未定義", "missing_audit_input"),
        "rs": ("E0308", "型別不符", "AUDIT_NUMBER"),
        "sql": ("SqlInputError", "SQL", "SELEC 1;"),
        "sh": ("Syntax error", "Shell", "if then"),
        "toml": ("table", "TOML", "[toolchain" if k == "c31" else "[package"),
    }[lang]
    assert expected in err and tip in row["tip"], row["tip"]
    bad = versions(k, ITEMS[k])["error"].splitlines()
    n = row["line"]
    assert (
        0 < n <= len(bad) and token in bad[n - 1] and row.get("jump") == bad[n - 1]
    ), (n, row.get("jump"))
    return expected


def read(paths):
    rows = {}
    for path in paths:
        with open(path, encoding="utf-8") as f:
            for line in f:
                row = json.loads(line)
                rows.setdefault(row["key"], {})[row["phase"]] = row
    return rows


def validate(rows, keys):
    failures = []
    for k in keys:
        for phase in ("base", "edit", "error"):
            try:
                row = rows[k][phase]
                if phase == "error":
                    check_error(k, row)
                else:
                    check_success(k, phase, row)
            except (AssertionError, KeyError) as exc:
                failures.append((k, phase, str(exc)))
    return failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+")
    parser.add_argument(
        "--variants",
        type=Path,
        help="Also verify all three language versions of each lesson change",
    )
    parser.add_argument(
        "--partial", action="store_true", help="Check only complete three-run records"
    )
    args = parser.parse_args()
    records = read(args.logs)
    keys = [k for k in ITEMS if not args.partial or len(records.get(k, {})) == 3]
    issues = validate(records, keys)
    print(len(keys), "examples,", len(issues), "failed checks")
    if args.variants:
        changes = {}
        for line in args.variants.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            changes[r["key"], r["case"]] = r
        previous = len(issues)
        for num, case in enumerate(CASES, 1):
            i = case["group"]
            for j, lang in enumerate(("py", "go", "rs")):
                k = f"s{i:02}" + lang
                value = case["expected"]
                try:
                    test_result(
                        i,
                        j,
                        changes[k, num],
                        value[j] if isinstance(value, list) else value,
                    )
                except (AssertionError, KeyError) as e:
                    issues.append((k, num, str(e)))
        print(
            3 * len(CASES), "lesson changes,", len(issues) - previous, "failed checks"
        )
    for failure in issues:
        print(*failure)
    raise SystemExit(int(bool(issues) or not keys))
