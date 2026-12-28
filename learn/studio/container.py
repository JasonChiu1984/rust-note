"""Only run as the entry point of the disposable, offline image."""

import json
import socket
import subprocess as sp
import sys
import time
from pathlib import Path


def run(argv, cwd=".", text=""):
    print("$", *argv, file=sys.stderr, flush=True)
    rc = sp.run(argv, cwd=cwd, input=text.encode(), check=False).returncode
    if rc:
        raise SystemExit(rc)


def http_demo(test):
    run(["cargo", "build", "--locked", "--bin", "harbor"])
    server = sp.Popen(["/home/student/target/debug/harbor"])
    try:
        for _ in range(100):
            try:
                with socket.create_connection(("127.0.0.1", 3100), timeout=0.25):
                    break
            except OSError:
                if server.poll() is not None:
                    raise RuntimeError("Harbor 已結束")
                time.sleep(0.1)
        else:
            raise TimeoutError("Harbor 啟動逾時")
        run(["python3", "tests/demo_check.py"] if test else ["sh", "demo.sh"])
    finally:
        server.terminate()
        server.wait(timeout=5)


def main():
    request = json.load(sys.stdin)
    paths = json.loads(Path("/runner/paths.json").read_text())
    key = request["key"]
    path = Path(paths[key])
    path.parent.mkdir(exist_ok=True)
    path.write_text(request["code"])
    lang = path.suffix
    stdin = request.get("stdin", "")
    if key[0] == "s":
        lesson = key[:3]
        test = int(lesson[1:]) >= 50
        if lang == ".go":
            cmd = (
                ["go", "test", "-count=1", "-v", "./" + lesson]
                if test
                else ["go", "run", "./" + lesson]
            )
        elif lang == ".rs":
            cmd = (
                ["cargo", "test", "--locked", "--test", lesson]
                if test
                else ["cargo", "run", "--locked", "--quiet", "--example", lesson]
            )
        else:
            cmd = ["python3", str(path.relative_to("atlas"))]
        run(cmd, "atlas", stdin)
    elif key[0] == "m" and len(key) > 3:
        lesson = key[:3]
        cmd = {
            ".rs": ["cargo", "run", "--locked", "--quiet", "--bin", lesson, "--"],
            ".go": ["go", "run", "-mod=readonly", "./" + lesson],
            ".py": ["python3", lesson + "/main.py"],
        }[lang]
        run(cmd + [request.get("arg", "")], "modules", stdin)
    elif key in ("c26", "c45"):
        http_demo(key == "c45")
    elif path.name == "verify.sh":
        run(["sh", "verify.sh"])
    elif lang == ".py":
        run(["python3", str(path)], text=stdin)
    elif lang == ".go":
        run(["go", "run", str(path)], text=stdin)
    elif path.parent.name == "examples":
        run(["cargo", "run", "--quiet", "--locked", "--example", path.stem], text=stdin)
    elif path.parent.name == "tests":
        run(["cargo", "test", "--locked", "--test", path.stem])
    else:
        run(["cargo", "test", "--locked"])


if __name__ == "__main__":
    main()
