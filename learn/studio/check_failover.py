"""Opt-in Pages smoke test. Force primary outages, use real Binder for all runs."""

import argparse
import shutil
import time

from audit import ITEMS, LIVE, launch, run, versions
from playwright.sync_api import sync_playwright
from verify_audit import check_error, check_success


def exercise(p):
    p.goto(LIVE)
    p.evaluate("""()=>{
   window.WebSocket=undefined
   const fetch0=window.fetch
   window.calls=[]
   window.fetch=(u,o={})=>{
    const host=new URL(u,location.href).host
    if(host.startsWith('play.')||host.endsWith('jsdelivr.net'))return Promise.resolve(new Response('denied',{status:403}))
    if(host.includes('mybinder.org'))calls.push([host,o.method||'build'])
    return fetch0(u,o)
   }
 }""")
    launch(p, "l04net")
    t = time.monotonic()
    p.click("#warm")
    p.wait_for_function("document.querySelector('#stopRun').disabled", timeout=800000)
    print("Warm-up", p.inner_text("#runStatus"), time.monotonic() - t)
    assert p.evaluate("calls.length===1&&calls[0][1]==='build'")
    check_success("l04net", "base", run(p, "l04net", "base", None))
    for k in [
        "s01py",
        "s45go",
        "s50rs",
        "l01rs",
        "l03go",
        "l02py",
        "m03rs",
        "c2",
        "s01rs",
    ]:
        launch(p, k)
        if p.locator("#preferWasm").count():
            p.uncheck("#preferWasm")
        if p.locator("#goBinder").count():
            p.uncheck("#goBinder")
        previous = p.evaluate("calls.length")
        p.click("#execute")
        p.wait_for_selector("#useBinder", timeout=60000)
        assert p.evaluate("calls.length") == previous
        t = time.monotonic()
        p.click("#useBinder")
        p.wait_for_selector("#execute:enabled", timeout=180000)
        r = p.evaluate(
            """()=>{let t=q=>document.querySelector(q)?.textContent||'';return {status:t('#runStatus'),out:t('#stdout'),err:t('#stderr')}}"""
        )
        print("Backup", k, round(time.monotonic() - t, 2), r["status"])
        check_success(k, "base", r)
    for k in ["c16", "l04net", "m03go", "m09go", "m11go"]:
        launch(p, k)
        for phase in ["edit", "error", "base"]:
            if phase == "base":
                p.once("dialog", lambda d: d.accept())
                p.click("#restore")
            r = run(p, k, phase, versions(k, ITEMS[k])[phase])
            print(k, phase, r["status"], r["seconds"])
            if phase != "error":
                check_success(k, phase, r)
            else:
                check_error(k, r)
            if k.endswith("go"):
                assert ("/home/student/lessons/" in r["err"]) == (phase == "base")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--online",
        required=True,
        action="store_true",
        help="Launch a disposable Binder server",
    )
    parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        try:
            exercise(browser.new_page())
        finally:
            browser.close()
