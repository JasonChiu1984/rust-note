"""Jupyter Server extension inside a single reader's disposable Binder pod."""

import asyncio
import errno
import os
import shutil
import signal
import sys
import tempfile
from contextlib import ExitStack
from pathlib import Path

from container import lesson_paths
from jupyter_server.base.handlers import APIHandler
from jupyter_server.utils import url_path_join
from tornado.web import HTTPError

HERE = Path(__file__).parent
PATHS = lesson_paths()
ENV = {
    k: v
    for k, v in os.environ.items()
    if k
    in {
        "HOME",
        "HARBOR_ONLINE",
        "PATH",
        "LANG",
        "RUSTUP_HOME",
        "GOMAXPROCS",
        "GOTELEMETRY",
        "CGO_ENABLED",
        "GOPROXY",
        "GOTOOLCHAIN",
        "CARGO_PROFILE_DEV_DEBUG",
        "CARGO_PROFILE_TEST_DEBUG",
        "CARGO_INCREMENTAL",
        "CARGO_BUILD_JOBS",
        "CARGO_TARGET_DIR",
        "CARGO_NET_OFFLINE",
    }
}


async def execute(body):
    # Keep source and compiler output on the same user workspace volume.
    # go run and migration/verify.py both build short-lived executables.
    with ExitStack() as stack:
        parent = stack.enter_context(
            tempfile.TemporaryDirectory(dir=Path.home(), prefix="harbor-")
        )
        env = {**ENV, "TMPDIR": parent}
        # SQLite integration tests create many short-lived WAL databases.
        # Use a private memory-backed directory for test data only. Keep
        # compilers, Go executables and build outputs on the home volume.
        try:
            if shutil.disk_usage("/dev/shm").free >= 16 * 1024 * 1024:
                data = stack.enter_context(
                    tempfile.TemporaryDirectory(dir="/dev/shm", prefix="harbor-")
                )
                env["CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER"] = (
                    "env TMPDIR=" + data
                )
        except OSError:
            pass  # Some hubs have no usable shared memory mount.
        cwd = shutil.copytree("/lab", Path(parent) / "lesson")
        proc = await asyncio.create_subprocess_exec(
            sys.executable,
            "-I",
            HERE / "container.py",
            cwd=cwd,
            env=env,
            start_new_session=True,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        async def read(stream):
            buf = bytearray()
            while chunk := await stream.read(8192):
                buf.extend(chunk)
                if len(buf) > 96000:
                    raise ValueError("輸出超過 96 KB，請縮小迴圈或減少列印。")
            return buf.decode(errors="replace")

        try:
            proc.stdin.write(body)
            proc.stdin.close()
            out, err, rc = await asyncio.wait_for(
                asyncio.gather(read(proc.stdout), read(proc.stderr), proc.wait()), 150
            )
            return {"ok": rc == 0, "out": out, "err": err}
        finally:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            await proc.wait()


class Runner(APIHandler):
    def authorize_job(self):
        # Never accept browser cookies for this API, even for the same user.
        if not self.current_user or not self.token_authenticated:
            raise HTTPError(403)
        self.set_header("Cache-Control", "no-store")
        return self.settings["harbor_job"]

    async def post(self, job):
        state = self.authorize_job()
        if state["id"] == job:
            return self.finish({"running": True})
        if state["task"] and not state["task"].done():
            raise HTTPError(409)
        if len(self.request.body) > 128000:
            raise HTTPError(413)
        data = self.get_json_body()
        if (
            not isinstance(data, dict)
            or not all(isinstance(v, str) for v in data.values())
            or data.get("key") not in PATHS
            or "code" not in data
        ):
            raise HTTPError(400)
        state.update(id=job, task=asyncio.create_task(execute(self.request.body)))
        # The short POST wait saves a second round trip for fast programs.
        # A client losing the response still resumes via the original ID.
        if self.get_argument("wait", "") == "1":
            return await self.get(job)
        self.finish({"running": True})

    async def get(self, job):
        state = self.authorize_job()
        if state["id"] != job:
            raise HTTPError(404)
        if not state["task"].done() and self.get_argument("wait", "") == "1":
            # A dropped HTTP request must not cancel the computation.
            await asyncio.wait({state["task"]}, timeout=6)
            if state["id"] != job:
                raise HTTPError(404)
        if not state["task"].done():
            return self.finish({"running": True})
        try:
            result = state["task"].result()
        except asyncio.CancelledError:
            result = {"ok": False, "out": "", "err": "已停止。"}
        except TimeoutError:
            result = {"ok": False, "out": "", "err": "執行逾時（150 秒）。"}
        except ValueError as e:
            result = {"ok": False, "out": "", "err": str(e)}
        except OSError as exc:
            # copytree can wrap per-file OSErrors in shutil.Error. Never
            # expose the paths or the contents of those exceptions.
            full = exc.errno in (errno.ENOSPC, errno.EDQUOT) or (
                isinstance(exc, shutil.Error)
                and (
                    "No space left on device" in str(exc)
                    or "Disk quota exceeded" in str(exc)
                )
            )
            message = (
                "教室暫存空間不足。請下載草稿，重新整理網頁以建立新教室。"
                if full
                else "無法啟動編譯器，請重新連線。"
            )
            result = {"ok": False, "out": "", "err": message}
        except Exception:  # noqa: BLE001 - never expose server exceptions to a browser
            result = {"ok": False, "out": "", "err": "無法啟動編譯器，請重新連線。"}
        self.finish(result)

    async def delete(self, job):
        state = self.authorize_job()
        if state["id"] != job:
            raise HTTPError(404)
        if not state["task"].done():
            state["task"].cancel()
            await asyncio.gather(state["task"], return_exceptions=True)
        self.finish({"running": False})


def _load_jupyter_server_extension(serverapp):
    app = serverapp.web_app
    app.settings["harbor_job"] = {"id": None, "task": None}
    route = url_path_join(app.settings["base_url"], r"api/harbor/([a-f0-9]{32})")
    app.add_handlers(".*$", [(route, Runner)])
