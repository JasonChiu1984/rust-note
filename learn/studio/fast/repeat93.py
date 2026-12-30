"""Opt-in live benchmark. Edit twice in the same Rust editor and verify both outputs."""

import csv
import re
import shutil
import sys
import tempfile
from pathlib import Path

from audit93 import audit
from playwright.sync_api import sync_playwright


def measure(page, folder, key):
    audit.launch(page, key)
    source = audit.versions(key, audit.ITEMS[key])["edit"]
    marker = "check_" + key
    assert marker in source
    for i in (1, 2):
        audit.pace(folder, "rs")
        tag = marker + "_v" + str(i)
        result = audit.run(page, key, "edit", source.replace(marker, tag))
        assert tag in result["out"]
        assert (marker + "_v" + str(3 - i)) not in result["out"]
        audit.check_success(
            key, "edit", {**result, "out": result["out"].replace(tag, marker)}
        )
        cargo = re.search(r"Finished .*? in ([\d.]+)s", result["err"])
        dataset = page.locator("#runTime").evaluate("t=>({...t.dataset})")
        yield [
            key,
            i,
            dataset["transport"],
            cargo[1] if cargo else "",
            dataset.get("firstOutputMs", ""),
            result["seconds"],
        ]


if __name__ == "__main__":
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as d:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page()
        page.goto(audit.LIVE, timeout=60000)
        assert page.evaluate("studioCatalog.items") == audit.ITEMS
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(
            ["key", "edit", "transport", "cargo_s", "first_stdout_ms", "end_s"]
        )
        for key in [
            "c2",
            "s12rs",
            "s15rs",
            "s16rs",
            "s17rs",
            "s41rs",
            "m10rs",
            "l01rs",
        ]:
            writer.writerows(measure(page, Path(d), key))
        browser.close()
