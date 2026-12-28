"""Execute the changes in the lesson text through the public editor."""

import argparse
import json
import re
import shutil
import time
from pathlib import Path

from audit import HERE, ITEMS, LIVE, launch, run
from playwright.sync_api import sync_playwright

CASES = json.loads(
    (HERE.parents[1] / "interactive/harbor/atlas/variants.json").read_text()
)


def test_result(i, j, r, expected):
    if i < 50:
        assert r["status"] == "執行成功" and r["out"] == expected + "\n", (
            r["status"],
            r["out"][:150],
            expected,
        )
        return
    log = r["out"] + "\n" + r["err"]
    assert r["status"] == "執行失敗" and "斷言" in r["tip"], r["tip"]
    if i == 50:
        reason = [r"7 != 8", r"got 7, want 8", r"left:\s*7\s+right:\s*8"][j]
        assert re.search(reason, log), log[:220]
    else:
        failed, passed = [
            ("FAIL: test_add", "test_zero"),
            ("--- FAIL: TestAdd", "--- PASS: TestZero"),
            ("test addition ... FAILED", "test zero ... ok"),
        ][j]
        assert failed in log and passed in log, log[:220]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lang", choices=["py", "go", "rs"])
    parser.add_argument("log", type=Path)
    parser.add_argument("groups", type=int, nargs="*")
    opt = parser.parse_args()
    j = ["py", "go", "rs"].index(opt.lang)
    failures = []
    assert not set(opt.groups) - set(range(1, 52)), "Invalid group"
    # File and unit-test lessons need additional runtime support. Exercise those first.
    work = sorted(
        enumerate(CASES, 1), key=lambda pair: pair[1]["group"] not in (44, 45, 50, 51)
    )
    with sync_playwright() as pw, opt.log.open("a", encoding="utf-8") as log:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page()
        page.goto(LIVE, timeout=60000)
        assert page.evaluate("studioCatalog.items") == ITEMS
        for num, c in work:
            i = c["group"]
            if opt.groups and i not in opt.groups:
                continue
            k = f"s{i:02}" + opt.lang
            before, after = c["patch"][j]
            src = ITEMS[k]["code"]
            assert src.count(before) == 1
            expected = c["expected"]
            if isinstance(expected, list):
                expected = expected[j]
            for attempt in range(3):
                launch(page, k)
                start = time.monotonic()
                r = run(page, k, "variant", src.replace(before, after, 1))
                print(
                    json.dumps(dict(case=num, **r), ensure_ascii=False),
                    file=log,
                    flush=True,
                )
                if j:
                    time.sleep(max(0.2, 3 - (time.monotonic() - start)))
                if r["status"].startswith(("執行成功", "執行失敗")):
                    break
                print(k, r["status"], flush=True)
                time.sleep(30 if "429" in r["status"] else 8)
            try:
                test_result(i, j, r, expected)
                print(num, k, "OK", flush=True)
            except AssertionError as e:
                print(num, k, "FAIL", e, flush=True)
                failures.append(num)
        browser.close()
    if failures:
        raise SystemExit(f"Check cases {failures}")


if __name__ == "__main__":
    main()
