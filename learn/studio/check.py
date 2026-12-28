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
    "keys",
    nargs="*",
    help="Example IDs, 'all', 'binder' (26 native cases), or 'changes' (edited code)",
)
args = parser.parse_args()
if args.keys and not args.online:
    parser.error("Selecting remote tests requires --online")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check_changes(page, entries):
    """Exercise the real editors, backend and compiler diagnostics together."""

    def change(key, old, new):
        page.evaluate("k=>Studio.open(k)", key)
        src = entries[key]["code"]
        assert old in src
        page.click(".cm-content")
        page.keyboard.press("Control+a")
        page.keyboard.insert_text(src.replace(old, new, 1))
        page.keyboard.press("Control+Enter")
        page.wait_for_selector("#execute:enabled", timeout=905000)
        return page.inner_text("#runStatus"), page.text_content("#terminal")

    status, log = change("l04net", "3, 2, 253", "3, 2, 375")
    assert status.startswith("執行成功") and "01 77" in log and "37.5 °C" in log, (
        status,
        log[:600],
    )
    print("Modbus TCP 375 → 37.5 °C", flush=True)
    status, log = change("l04net", "start = 0", "start = 1")
    assert status == "執行失敗" and "83 02" in log and "非法資料位址" in log, (
        status,
        log[:600],
    )
    print("Modbus TCP exception 02", flush=True)
    status, log = change(
        "l05net",
        'client.get_node(ua.NodeId("Temp"',
        'client.get_node(ua.NodeId("Missing"',
    )
    assert status == "執行失敗" and "BadNodeIdUnknown" in log, (status, log[:600])
    page.click("#lineJump")
    assert "Missing" in page.evaluate("window.getSelection().toString()")
    print("OPC UA BadNodeIdUnknown → client.get_node", flush=True)
    status, log = change("c15", "[dependencies]", "[dependencies")
    assert status == "執行失敗" and "右中括號" in log, (status, log[:600])
    page.click("#lineJump")
    assert "[dependencies" in page.evaluate("window.getSelection().toString()")
    print("Cargo.toml → [dependencies", flush=True)
    page.evaluate("Studio.open('m03go')")
    page.fill("#param", "1")
    page.click("#execute")
    page.wait_for_selector("#execute:enabled", timeout=905000)
    assert page.text_content("#stdout") == "accept\n"
    print("Go CGO custom argument 1 → accept", flush=True)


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
    cloud = [k for k, v in entries.items() if v.get("cloud")]
    assert len(cloud) == 26
    for k in cloud:
        page.evaluate("k=>Studio.open(k)", k)
        assert page.is_enabled("#execute") and not page.locator("#pair").count(), k
        assert "Binder" in page.inner_text(".runbox h3")
        page.keyboard.press("Escape")
    print(len(cloud), "Binder editors ready without pairing")
    if not args.online:
        return
    if args.keys == ["changes"]:
        check_changes(page, entries)
        assert not errors, errors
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
        samples = list(entries)
    elif samples == ["binder"]:
        samples = cloud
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
        page.evaluate("k=>Studio.open(k)", k)
        page.click("#execute")
        page.wait_for_selector(
            "#execute:enabled", timeout=905000 if v.get("cloud") else 72000
        )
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
        if v.get("cloud") and not v.get("cases"):
            markers = {
                "c26": '"kind":"confirmed"',
                "c27": "14 passed",
                "c28": "6 passed",
                "c29": "3 passed",
                "c30": "e14 → 15",
                "c41": "queue: 64 rows x 3 OK",
                "c45": "HTTP demo OK",
                "l04net": "00 07 00 00 00 05 01 03 02 00 fd",
                "l05net": "Good 25.3 °C",
            }
            assert markers.get(k, "14 passed") in log, (k, log[:600])
        if target is not None:
            assert page.text_content("#stdout") == target + "\n", (k, log[:800])
        print(k, status, flush=True)
        page.click(".dialogBar button")
        assert not errors, errors
        if not v.get("cloud") and v["lang"] != "py":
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
