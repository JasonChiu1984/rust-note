"""Public editor regression for changing inputs without changing the source."""

import shutil
from pathlib import Path

from audit97 import ITEMS, LIVE, baseline, check_success, launch, run
from playwright.sync_api import sync_playwright

cases = {
    "c32 c33 c34": ("A,2\n", "OK A 2"),
    "c35 c37": ("1 2\n", "OK 9 3"),
    "c38 c39 c40": ("4\n7\n", "OK 6\nNO 6"),
    "l01rs": (
        ITEMS["l01rs"]["input"].replace("stock", "new"),
        "/articles/new\n/articles/rust",
    ),
    "l02rs": (
        ITEMS["l02rs"]["input"].replace("104.00", "102.00"),
        "2025-01-06  Δ 0.00%  MA3 101.33",
    ),
    "l03rs": (
        ITEMS["l03rs"]["input"].replace("1.5\n", "1.0\n"),
        "3 h  21.2–23.1 °C  1.2 mm",
    ),
}


def check(p, k, expected):
    row = run(p, k, "base", None)
    assert row["status"].startswith("執行成功"), (k, row["status"])
    assert row["out"].rstrip("\n") == expected, (k, row["out"], expected)
    assert p.inner_text("#runTime").split(" · ")[0] in ["WebAssembly", "Pyodide"]


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        p = browser.new_page()
        p.goto(LIVE, timeout=60000)
        assert p.evaluate("studioCatalog.items") == ITEMS
        for key in baseline:
            if "cases" in ITEMS[key]:
                launch(p, key)
                for i, (_, expected, _) in enumerate(ITEMS[key]["cases"]):
                    p.select_option("#preset", str(i))
                    check(p, key, expected)
                print(key, len(ITEMS[key]["cases"]))
        for keys, (value, expected) in cases.items():
            for key in keys.split():
                launch(p, key)
                p.fill("#stdinput", value)
                check(p, key, expected)
                p.once("dialog", lambda d: d.accept())
                p.click("#restore")
                check_success(key, "base", run(p, key, "base", None))
                print(key, "changed and restored")

        # A different, valid binary must never be run under the wrong lesson.
        other = p.evaluate("fastLessons.binaries.c3")
        artifact = Path(__file__).parent / "bin" / (other + ".gz")

        def substitute(route):
            route.fulfill(body=artifact.read_bytes(), content_type="application/gzip")

        p.route("**/fast/bin/*.gz", substitute)
        launch(p, "c2")
        check_success("c2", "base", run(p, "c2", "base", None))
        assert "Rust Playground（備援）" in p.inner_text("#runTime")
        print("Module mismatch detected, Rust Playground fallback OK")
        browser.close()


if __name__ == "__main__":
    main()
