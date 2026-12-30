"""Opt-in mobile viewport smoke test for 27 edits in one live Binder room."""

import shutil
import time

from audit93 import audit, previous
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=shutil.which("chromium"))
    p = b.new_page(viewport={"width": 360, "height": 780})
    p.set_default_timeout(20000)
    calls = []
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)[:120]))
    p.on(
        "request",
        lambda r: (
            calls.append("launch" if "/build/gh/" in r.url else r.method)
            if "/api/harbor/" in r.url or "/build/gh/" in r.url
            else None
        ),
    )
    p.goto(audit.LIVE + "#s50/go", timeout=60000)
    p.wait_for_selector("[data-prime]")
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not calls
    t = time.monotonic()
    p.click("[data-prime]")
    print("opened", p.inner_text(".primer span"), flush=True)
    p.click("[data-studio=s50go]")
    assert p.is_checked("#goBinder")
    p.wait_for_function(
        "HarborOnline.connected() || !HarborOnline.priming()", timeout=750000
    )
    print(
        "startup", round(time.monotonic() - t, 2), calls, p.inner_text(".primer span")
    )
    assert p.evaluate("HarborOnline.connected()") and "POST" not in calls
    for k in ["s50go", "s51go"] + [
        r["key"]
        for r in previous.values()
        if r["language"] == "go" and r["key"] not in ("s50go", "s51go")
    ]:
        if k != "s50go":
            audit.launch(p, k)
        for phase in ["edit", "error"]:
            r = audit.run(p, k, phase, audit.versions(k, audit.ITEMS[k])[phase])
            print(
                k,
                phase,
                r["seconds"],
                r["status"],
                p.inner_text("#runTime"),
                flush=True,
            )
            if phase == "error":
                audit.check_error(k, r)
            else:
                audit.check_success(k, phase, r)
    print("requests", calls, "errors", errors)
    assert calls.count("launch") == 1 and calls.count("POST") == 54 and not errors
    b.close()
