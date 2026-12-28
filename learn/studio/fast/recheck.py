"""Measure three real click-to-result times per lesson in a single public tab."""

import argparse
import json
import shutil
import statistics
import time
from pathlib import Path

from audit97 import ITEMS, LIVE, baseline, check_success, groups, launch, native, run
from playwright.sync_api import sync_playwright


def test(page, key, playground):
    launch(page, key)
    startup = 0
    if key in native and not playground:
        page.check("#preferNative")
        if page.is_visible("#warm"):
            begin = time.monotonic()
            page.click("#warm")
            page.wait_for_function(
                "document.querySelector('#stopRun').disabled", timeout=730000
            )
            startup = round(time.monotonic() - begin, 3)
            status = page.inner_text("#runStatus")
            assert "已就緒" in status, status
    service = (
        ("Rust Playground" if playground else "Binder")
        if key in native
        else "Pyodide"
        if ITEMS[key]["lang"] == "py"
        else "WebAssembly"
    )
    times = []
    labels = []
    for _ in range(3):
        row = run(page, key, "base", None)
        check_success(key, "base", row)
        label = page.inner_text("#runTime")
        assert label.startswith(service + " · "), label
        times.append(row["seconds"])
        labels.append(label.split(" · ")[-1])
    return {
        "key": key,
        "engine": service,
        "startup": startup,
        "times": times,
        "display": labels,
        "median": statistics.median(times),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument(
        "--playground",
        action="store_true",
        help="Keep the four native examples on the default Rust Playground",
    )
    cli.add_argument(
        "--native-only",
        action="store_true",
        help="Only measure the four lock and thread tests",
    )
    args = cli.parse_args()
    with sync_playwright() as pw, args.output.open("x") as log:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        p = browser.new_page()
        errors = []
        p.on("pageerror", lambda err: errors.append(str(err)[:120]))
        p.goto(LIVE, timeout=60000)
        assert p.evaluate("studioCatalog.items") == ITEMS
        for group in groups:
            for key in group:
                if args.native_only and key not in native:
                    continue
                record = test(p, key, args.playground)
                print(json.dumps(record, ensure_ascii=False), file=log, flush=True)
                print(
                    key, baseline[key], record["times"], record["display"], flush=True
                )
                assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
