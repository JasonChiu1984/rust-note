"""Run one of 20 independent Chromium groups against the public classroom.

The first execution, two immediate repeats, edits and compiler diagnostics
are kept separately. Each group gets a fresh browser profile.
"""

import argparse
import csv
import fcntl
import json
import shutil
import statistics
import sys
import time
from pathlib import Path

from playwright.sync_api import Error as BrowserError
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from audit import ITEMS, LIVE, launch, run, versions
from verify_audit import check_error, check_success

native = ["c42", "m07", "m11", "m12"]
baseline = {
    r["key"]: float(r["previous_seconds"])
    for r in csv.DictReader((HERE.parent / "timings.csv").open())
    if float(r["final_binder_seconds"] or r["round2_seconds"])
    >= float(r["previous_seconds"])
}
groups = []
for language in ["rs", "go", "py"]:
    keys = [
        k
        for k in baseline
        if k not in native
        and ("rs" if ITEMS[k]["lang"] == "sql" else ITEMS[k]["lang"]) == language
    ]
    groups.extend(keys[i : i + 5] for i in range(0, len(keys), 5))
groups.append(native)
assert len(groups) == 20 and len(baseline) == 97


def pace(folder, backend):
    # Bound aggregate traffic when multiple reviewers share a workspace.
    with (folder / (backend + ".pace")).open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        last = float(f.read() or 0)
        time.sleep(max(0, 3.05 - (time.monotonic() - last)))
        f.truncate(0)
        f.write(str(time.monotonic()))
        f.flush()


def measure(page, key, folder):
    item = ITEMS[key]
    engine = "py" if item["lang"] == "py" else "go" if item["lang"] == "go" else "rs"
    launch(page, key)
    if page.locator("#goBinder").count():
        page.uncheck("#goBinder")
    result = {"key": key, "baseline": baseline[key], "trials": []}
    native_mode = key in native
    if native_mode:
        page.check("#preferNative")
        if page.is_visible("#warm"):
            started = time.monotonic()
            page.click("#warm")
            page.wait_for_function(
                "document.querySelector('#stopRun').disabled", timeout=730000
            )
            result["startup"] = round(time.monotonic() - started, 3)
            assert "已就緒" in page.inner_text("#runStatus")
    expected = (
        "Binder" if native_mode else "Pyodide" if engine == "py" else "WebAssembly"
    )
    for phase in ["base"] * 3 + ["edit", "error"]:
        if phase == "edit" and native_mode:
            page.uncheck("#preferNative")
        if phase != "base" and engine != "py":
            pace(folder, engine)
        row = run(page, key, phase, versions(key, item)[phase])
        label = page.inner_text("#runTime")
        row["engine"] = label.split(" · ")[0]
        result["trials"].append(row)
        assert row["engine"] == (
            expected
            if phase == "base" or engine == "py"
            else "Go Playground"
            if engine == "go"
            else "Rust Playground"
        ), label
        if phase == "error":
            check_error(key, row)
        else:
            check_success(key, phase, row)
    result["median"] = statistics.median(t["seconds"] for t in result["trials"][:3])
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("group", type=int, choices=range(1, 21))
    cli.add_argument("folder", type=Path)
    cli.add_argument("--only", nargs="+")
    args = cli.parse_args()
    folder = args.folder
    folder.mkdir(parents=True, exist_ok=True)
    keys = args.only or groups[args.group - 1]
    assert set(keys) <= set(groups[args.group - 1])
    bad = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        p = browser.new_page()
        p.set_default_timeout(15000)
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)[:150]))
        p.goto(LIVE, timeout=60000)
        assert p.evaluate("studioCatalog.items") == ITEMS
        assert p.evaluate("typeof LessonSpeed") == "object"
        for key in keys:
            try:
                r = measure(p, key, folder)
                assert not errors, errors
                (folder / (key + ".json")).write_text(
                    json.dumps(r, ensure_ascii=False, indent=2) + "\n"
                )
                print(
                    key,
                    r.get("startup", ""),
                    [t["seconds"] for t in r["trials"]],
                    r["baseline"],
                    "->",
                    r["median"],
                    r["trials"][0]["engine"],
                    flush=True,
                )
            except (AssertionError, BrowserError, OSError, ValueError) as e:
                bad.append(key)
                print("FAILED", key, type(e).__name__, str(e)[:230], flush=True)
                errors.clear()
        browser.close()
    if bad:
        raise SystemExit("Review " + str(bad))


if __name__ == "__main__":
    main()
