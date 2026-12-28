"""Check editor coverage. --online runs selected public samples via the real engines."""

import argparse
import http.server
import json
import os
import shutil
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[2]
os.chdir(root)
parser = argparse.ArgumentParser()
parser.add_argument("--live", action="store_true")
parser.add_argument(
    "--online",
    action="store_true",
    help="Run original public examples via the official services",
)
parser.add_argument(
    "keys", nargs="*", help="Example IDs, or 'all' to check the complete direct catalog"
)
args = parser.parse_args()
if args.keys and not args.online:
    parser.error("Selecting remote tests requires --online")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(page, url):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url + "#c2", timeout=60000)
    entries = page.evaluate("studioCatalog.items")
    assert len(entries) == 263
    for key, v in entries.items():
        base = Path("learn/studio" if key.startswith("l") else "interactive/harbor")
        assert (base / v["path"]).read_text() == v["code"], key
    missing = page.evaluate("""()=>{
      const missing=[]
      for(const id in studioCatalog.items){
        if(id.startsWith('l'))continue
        current=id.match(/^[scm][0-9]+/)[0]
        book=current[0]
        const t=id.slice(current.length)||(book==='c'?'read':'src')
        lesson(t);enhance()
        if(!document.querySelector('[data-studio="'+id+'"]'))missing.push(id)
      }
      for (let i=1;i<=5;i++){
        const k="l0"+i
        Field.render(k)
        for(const lang of ['py','go','rs','net']){
          const id=k+lang
          if(studioCatalog.items[id]&&!document.querySelector('[data-field="'+id+'"]'))missing.push(id)
        }
      }
      route()
      return missing
    }""")
    assert not missing, missing
    print(len(entries), "editor sources and launch buttons verified")
    page.click('[data-studio="c2"]')
    page.click(".cm-content")
    page.keyboard.press("Control+a")
    page.keyboard.insert_text('fn main(){println!("draft");}')
    page.keyboard.press("Escape")
    page.reload(timeout=60000)
    page.click('[data-studio="c2"]')
    assert "draft" in page.inner_text(".cm-content")
    page.once("dialog", lambda d: d.accept())
    page.click("#restore")
    assert "TEA" in page.inner_text(".cm-content")
    page.keyboard.press("Escape")
    assert not errors, errors
    if not args.online:
        return
    samples = args.keys or [
        "s24py",
        "s24go",
        "s24rs",
        "l01rs",
        "l02py",
        "l03go",
        "l04py",
        "l05rs",
    ]
    if samples == ["all"]:
        samples = [k for k, v in entries.items() if not v.get("private")]
    answers = json.loads(Path("interactive/harbor/atlas/expected.json").read_text())
    fields = [
        "/articles/stock\n/articles/rust",
        "2025-01-06  Δ 1.96%  MA3 102.00",
        "3 h  21.2–23.1 °C  1.7 mm",
        "25.3 °C",
        "RX 65536  TX 65536  MaxMessage 0  MaxChunk 0",
    ]
    for k in samples:
        start = time.monotonic()
        v = entries[k]
        assert not v.get("private"), "Needs personal container: " + k
        page.evaluate("k=>Studio.open(k)", k)
        page.click("#execute")
        page.wait_for_selector("#execute:enabled", timeout=72000)
        status = page.inner_text("#runStatus")
        log = page.text_content("#terminal")
        assert status.startswith("執行成功"), (k, status, log[:1200])
        target = None
        if k.startswith("s"):
            n = int(k[1:3])
            if n <= 49:
                target = answers[n - 1]
            else:
                assert ["Ran ", "--- PASS:", "test result: ok."][
                    ["py", "go", "rs"].index(v["lang"])
                ] in log, k
        if v.get("cases"):
            target = v["cases"][0][1]
        if v.get("field"):
            target = fields[int(k[1:3]) - 1]
        if target is not None:
            assert page.text_content("#stdout") == target + "\n", (k, log[:800])
        print(k, status, flush=True)
        page.click(".dialogBar button")
        assert not errors, errors
        if v["lang"] != "py":
            time.sleep(max(0, 4 - (time.monotonic() - start)))


url = "https://jasonchiu1984.github.io/rust-note/"
if not args.live:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=shutil.which("chromium"))
    check(b.new_page(), url)
    b.close()
