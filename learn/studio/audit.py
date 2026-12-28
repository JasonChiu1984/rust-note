"""Opt-in, sequential browser audit of public examples. Use one worker per engine."""

import argparse
import json
import re
import shutil
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
LIVE = "https://jasonchiu1984.github.io/rust-note/"
ITEMS = json.loads((HERE / "catalog.js").read_text().split("=", 1)[1][:-2])["items"]


def engine(v):
    if v.get("cloud"):
        return "binder"
    return "rs" if v["lang"] == "sql" else v["lang"]


def versions(k, v):
    code = v["code"]
    marker = "check_" + k
    lang = v["lang"]
    if lang == "rs":
        if v.get("tests") or (
            not v.get("cases")
            and not v.get("field")
            and not v["path"].startswith("examples/")
            and not k.startswith("s")
        ):
            edited = code + "\n#[test]\nfn " + marker + "() { assert_eq!(3 + 4, 7); }\n"
        else:
            edited = re.sub(
                r"fn\s+main\s*\(\s*\)[^{]*\{",
                lambda m: m[0] + '\n    println!("' + marker + '");',
                code,
                count=1,
            )
        broken = code + '\nconst AUDIT_NUMBER: u32 = "seven";\n'
    elif lang == "go":
        edited = code + '\nfunc init() { println("' + marker + '") }\n'
        broken = code + "\nvar auditNumber = missingAuditInput\n"
    elif lang == "py":
        edited = 'print("' + marker + '")\n' + code
        broken = "print(missing_audit_input)\n" + code
    elif lang == "sql":
        edited = (
            code.replace("ORDER BY 1", "ORDER BY 1 ASC")
            if k in ("m12", "c43")
            else code + "\nCREATE TEMP TABLE " + marker + "(n INTEGER);\n"
        )
        broken = "SELEC 1;\n" + code
    elif lang == "toml":
        edited = (
            code.replace(
                "[package]", '[package]\ndescription = "Harbor classroom exercise"'
            )
            if k == "c15"
            else code.replace('"rustfmt", "clippy"', '"clippy", "rustfmt"')
        )
        broken = code.replace("]", "", 1)
    else:
        edited = code + "\necho " + marker + "\n"
        broken = "if then\n" + code
    assert edited != code and broken != code, k
    return {"base": code, "edit": edited, "error": broken}


def launch(page, key):
    route = (
        "field/" + key[:3]
        if key[0] == "l"
        else key + "/read"
        if key[0] == "c"
        else key[:3] + "/" + (key[3:] or "src")
    )
    if page.locator("#modal[open]").count():
        page.click(".dialogBar button")
    page.evaluate("r=>{location.hash=r}", route)
    field = "field" if key[0] == "l" else "studio"
    page.click(f'[data-{field}="{key}"]', timeout=12000)
    if page.inner_text("#draft") != "原始範例":
        page.once("dialog", lambda d: d.accept())
        page.click("#restore")


def run(page, k, phase, src):
    if phase != "base":
        page.click(".cm-content")
        page.keyboard.press("Control+a")
        page.keyboard.insert_text(src)
        assert page.evaluate("k=>Studio.load(k).code", k) == src, k
    started = time.monotonic()
    page.click("#execute")
    page.wait_for_selector(
        "#execute:enabled", timeout=910000 if ITEMS[k].get("cloud") else 78000
    )
    row = page.evaluate("""()=>{const t=s=>document.querySelector(s)?.textContent||'';
      return {status:t('#runStatus'),out:t('#stdout'),err:t('#stderr'),tip:t('.diagnosis p'),
      line:Number(document.querySelector('#lineJump')?.dataset.row||0)}}""")
    if row["line"]:
        page.click("#lineJump")
        row["jump"] = page.evaluate("getSelection().toString()")
    return dict(key=k, phase=phase, seconds=round(time.monotonic() - started, 2), **row)


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("engine", choices=["binder", "rs", "go", "py"])
    a.add_argument("log", type=Path)
    a.add_argument("keys", nargs="*")
    a.add_argument("--phase", choices=["base", "edit", "error"])
    a.add_argument("--site", default=LIVE)
    opt = a.parse_args()
    keys = opt.keys or [k for k, v in ITEMS.items() if engine(v) == opt.engine]
    assert all(engine(ITEMS[k]) == opt.engine for k in keys)
    with sync_playwright() as pw, opt.log.open("a", encoding="utf-8") as log:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        p = browser.new_page()
        p.set_default_timeout(10000)
        p.goto(opt.site, timeout=60000)
        assert p.evaluate("studioCatalog.items") == ITEMS
        fatal = 0
        incomplete = []
        for key in keys:
            try:
                launch(p, key)
                for phase, src in versions(key, ITEMS[key]).items():
                    if opt.phase and phase != opt.phase:
                        continue
                    for attempt in range(3):
                        started = time.monotonic()
                        result = run(p, key, phase, src)
                        print(
                            json.dumps(result, ensure_ascii=False), file=log, flush=True
                        )
                        status = result["status"]
                        print(key, phase, status[:85], result["seconds"], flush=True)
                        if opt.engine in ("rs", "go"):
                            time.sleep(max(0.2, 3 - (time.monotonic() - started)))
                        if status.startswith(("執行成功", "執行失敗")):
                            fatal = 0
                            break
                        time.sleep((30 if "429" in status else 6) * (attempt + 1))
                    else:
                        incomplete.append((key, phase))
                        fatal += 1
                        if fatal >= 2:
                            raise SystemExit("service unavailable")
            except Exception as e:
                incomplete.append((key, "UI"))
                print("UI", key, type(e).__name__, str(e)[:150], flush=True)
                fatal += 1
                if fatal >= 3:
                    raise
                p.reload(timeout=60000)
        browser.close()
        if incomplete:
            raise SystemExit(f"Retry incomplete records: {incomplete}")


if __name__ == "__main__":
    main()
