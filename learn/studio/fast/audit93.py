"""Verify one review group in a fresh Chromium session on the deployed site."""

import argparse
import csv
import json
import shutil
import statistics
import time
from pathlib import Path

import audit97 as audit
from playwright.sync_api import Error as BrowserError
from playwright.sync_api import sync_playwright

previous = {
    r["key"]: r
    for r in csv.DictReader((audit.HERE / "results.csv").open())
    if int(r["latest_score"]) < 99
}
groups = [[k for k in group if k in previous] for group in audit.groups]
assert sum(map(len, groups)) == len(previous) == 93 and len(groups) == 20


def measure(p, key, folder, entry):
    v = audit.ITEMS[key]
    native = key in audit.native
    go = v["lang"] == "go"
    py = v["lang"] == "py"
    audit.launch(p, key)
    if (go or native) and p.is_visible("#warm"):
        start = time.monotonic()
        p.click("#warm")
        p.wait_for_function(
            "document.querySelector('#stopRun').disabled", timeout=730000
        )
        entry["startup"] = round(time.monotonic() - start, 3)
        status = p.inner_text("#runStatus")
        assert "已就緒" in status, status
    if native:
        p.check("#preferNative")
    if go:
        assert p.is_checked("#goBinder")
    for phase in ["base"] * 3 + ["edit", "error"]:
        if native and phase == "edit":
            p.uncheck("#preferNative")
        if not (py or go) and phase != "base":
            audit.pace(folder, "rs")
        row = audit.run(p, key, phase, audit.versions(key, v)[phase])
        row.update(
            p.evaluate("""()=>{const t=document.querySelector('#runTime')
        return {engine:t.textContent.split(' · ')[0],display:t.textContent.split(' · ')[1],
        transport:t.dataset.transport,firstOutputMs:Number(t.dataset.firstOutputMs)||null}}""")
        )
        entry["trials"].append(row)
        if phase == "base":
            engine = "Binder" if native else "Pyodide" if py else "WebAssembly"
        else:
            engine = "Binder" if go else "Pyodide" if py else "Rust Playground"
        assert row["engine"] == engine, (row["engine"], engine)
        if phase == "error":
            audit.check_error(key, row)
        else:
            audit.check_success(key, phase, row)
        assert row.get("transport"), row["status"]
    entry["median"] = statistics.median(r["seconds"] for r in entry["trials"][:3])
    entry["prior_edit"] = float(previous[key]["edit"])
    entry["prior_error"] = float(previous[key]["error"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("group", type=int, choices=range(1, 21))
    cli.add_argument("folder", type=Path)
    cli.add_argument("--only", nargs="+")
    args = cli.parse_args()
    keys = args.only or groups[args.group - 1]
    assert set(keys) <= set(groups[args.group - 1])
    args.folder.mkdir(exist_ok=True, parents=True)
    bad = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=shutil.which("chromium"))
        p = b.new_page()
        p.set_default_timeout(15000)
        p.goto(audit.LIVE, timeout=60000)
        assert p.evaluate("studioCatalog.items") == audit.ITEMS
        assert p.evaluate(
            "typeof RustStream==='object' && typeof HarborOnline.priming==='function'"
        )
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)[:120]))
        for key in keys:
            entry = {"key": key, "group": args.group, "trials": []}
            try:
                measure(p, key, args.folder, entry)
                assert not errors, errors
                print(
                    key,
                    entry.get("startup", 0),
                    [t["seconds"] for t in entry["trials"]],
                    entry["prior_edit"],
                    "->",
                    entry["trials"][3]["seconds"],
                    entry["trials"][3]["transport"],
                    flush=True,
                )
            except (AssertionError, BrowserError, ValueError) as e:
                entry["failure"] = str(e)[:200]
                print("FAILED", key, entry["failure"], flush=True)
                errors.clear()
                bad.append(key)
            (args.folder / (key + ".json")).write_text(
                json.dumps(entry, ensure_ascii=False, indent=2) + "\n"
            )
            if "failure" in entry and "startup" in entry and not entry["trials"]:
                break
        b.close()
    if bad:
        raise SystemExit("Review " + str(bad))


if __name__ == "__main__":
    main()
