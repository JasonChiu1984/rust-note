"""Serve a private copy. No host execution and no cross-origin RPC."""

import hmac
import http.server
import json
import os
import secrets
import subprocess
import threading
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATHS = json.loads(Path(__file__).with_name("paths.json").read_text())
TOKEN = secrets.token_urlsafe(24)
SLOT = threading.BoundedSemaphore(1)
PORT = 8787
origins = {f"http://{host}:{PORT}" for host in ["127.0.0.1", "localhost"]}
if os.getenv("CODESPACE_NAME"):
    domain = os.environ.get(
        "GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev"
    )
    origins.add(f"https://{os.environ['CODESPACE_NAME']}-{PORT}.{domain}")


def execute(job):
    name = "harbor-" + secrets.token_hex(10)
    command = [
        "docker",
        "run",
        "--rm",
        "-i",
        "--pull=never",
        "--name",
        name,
        "--network=none",
        "--memory=2g",
        "--cpus=2",
        "--pids-limit=160",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--ulimit",
        "fsize=268435456:268435456",
        "--log-driver=none",
        "harbor-class:1",
    ]
    proc = subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    limited = threading.Event()
    chunks = [bytearray(), bytearray()]

    def drain(stream, chunk):
        while data := stream.read1(8192):
            if len(chunk) + len(data) > 96000:
                limited.set()
                return
            chunk.extend(data)

    threads = [
        threading.Thread(target=drain, args=pair, daemon=True)
        for pair in zip([proc.stdout, proc.stderr], chunks)
    ]
    for t in threads:
        t.start()

    def feed():
        try:
            proc.stdin.write(json.dumps(job, ensure_ascii=False).encode())
            proc.stdin.close()
        except BrokenPipeError:
            pass

    threading.Thread(target=feed, daemon=True).start()
    deadline = time.monotonic() + 150
    while proc.poll() is None:
        if limited.wait(0.12) or time.monotonic() > deadline:
            subprocess.run(
                ["docker", "rm", "-f", name],
                capture_output=True,
                timeout=25,
                check=False,
            )
            proc.kill()
            proc.wait()
            return {
                "ok": False,
                "out": "",
                "err": "輸出超過 96 KB" if limited.is_set() else "執行逾時（150 秒）",
            }
    for t in threads:
        t.join()
    out, err = [s.decode(errors="replace") for s in chunks]
    if limited.is_set():
        return {"ok": False, "out": out, "err": "輸出超過 96 KB"}
    return {"ok": proc.returncode == 0, "out": out, "err": err}


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def log_message(self, *args):
        pass

    def send_bytes(self, data, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        if path in ("/", "/index.html"):
            data = (
                (ROOT / "index.html")
                .read_text()
                .replace("<html lang=", '<html data-private="true" lang=')
            )
            return self.send_bytes(data.encode(), "text/html; charset=utf-8")
        if any(p.startswith(".") or "\\" in p for p in path.split("/")) or not (
            ROOT / path.lstrip("/")
        ).resolve().is_relative_to(ROOT):
            return self.send_error(404)
        super().do_GET()

    def do_HEAD(self):
        self.send_error(405)

    def list_directory(self, *args):
        self.send_error(404)

    def do_POST(self):
        if self.path != "/run":
            return self.send_error(404)
        if self.headers.get("Origin") not in origins or not hmac.compare_digest(
            self.headers.get("X-Class-Key", "").encode(), TOKEN.encode()
        ):
            return self.send_error(403)
        try:
            n = int(self.headers["Content-Length"])
            if (
                not 0 < n <= 128000
                or self.headers.get_content_type() != "application/json"
            ):
                raise ValueError
            job = json.loads(self.rfile.read(n))
            if (
                not isinstance(job, dict)
                or not all(isinstance(v, str) for v in job.values())
                or job.get("key") not in PATHS
                or "code" not in job
            ):
                raise ValueError
        except (ValueError, TypeError):
            return self.send_error(400)
        if not SLOT.acquire(blocking=False):
            return self.send_error(429)
        try:
            result = execute(job)
        except (OSError, subprocess.SubprocessError):
            result = {"error": "請在終端機確認 Docker 已啟動並完成建置。"}
        finally:
            SLOT.release()
        self.send_bytes(json.dumps(result).encode(), "application/json")


if __name__ == "__main__":
    os.chdir(ROOT)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print("只供本人使用，連接埠請保持私人。配對碼", TOKEN, flush=True)
    print("開啟", max(origins), flush=True)
    server.serve_forever()
