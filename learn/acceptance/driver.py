from playwright.sync_api import sync_playwright
import os, shutil
from pathlib import Path
import threading, http.server

prod = "https://jasonchiu1984.github.io/rust-note/"
server = None
pw = sync_playwright().start()
b = pw.chromium.launch(executable_path=shutil.which("chromium"))
c = b.new_context(viewport={"width": 1280, "height": 860}, accept_downloads=True)
p = c.new_page()
p.set_default_timeout(5000)
errors = []
p.on("pageerror", lambda e: errors.append(str(e)))
if os.environ.get("HARBOR_TEST_LIVE") != "1":

    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    os.chdir(Path(__file__).resolve().parents[2])
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:" + str(server.server_port) + "/"
else:
    url = prod


def visit(s):
    p.goto(url + "#" + s, timeout=30000)
    p.wait_for_timeout(100)


def hit(a):
    p.locator('[data-a="' + a + '"]').first.click()


def finish():
    print("JS errors", errors)
    b.close()
    pw.stop()
    if server:
        server.shutdown()
        server.server_close()
    assert not errors
