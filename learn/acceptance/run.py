"""Run each of the twenty acceptance checks in an isolated process."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse, os, sys, subprocess, urllib.request

here = Path(__file__).resolve().parent
root = here.parents[1]
parser = argparse.ArgumentParser()
parser.add_argument(
    "--live",
    action="store_true",
    help="Verify the published assets first, then test the public site",
)
parser.add_argument(
    "checks",
    nargs="*",
    type=int,
    help="Optionally run specific check numbers from 1 to 20",
)
args = parser.parse_args()
if args.live:
    files = [
        "index.html",
        "library.html",
        "learn/app.js",
        "learn/style.css",
        "learn/content.js",
        "learn/mark.svg",
        "main.html",
        "atlas.html",
        "modules.html",
        "learn/studio/catalog.js",
        "learn/studio/editor.js",
        "learn/studio/runtime.js",
        "learn/studio/fast/runtime.js",
        "learn/studio/fast/manifest.js",
        "learn/studio/fast/worker.js",
        "learn/studio/python.js",
        "learn/studio/stream.js",
        "learn/studio/play.js",
        "learn/studio/field.js",
        "learn/studio/studio.js",
        "learn/studio/binder.js",
        "learn/studio/studio.css",
        "learn/studio/labs/list.html",
        "learn/studio/labs/next.html",
    ]
    for file in files:
        with urllib.request.urlopen(
            "https://jasonchiu1984.github.io/rust-note/" + file, timeout=60
        ) as r:
            if r.read() != (root / file).read_bytes():
                raise SystemExit("Published file differs from this checkout: " + file)
    print(len(files), "published assets match this checkout.", flush=True)


def run(i):
    if not 1 <= i <= 20:
        raise ValueError(i)
    env = dict(os.environ, HARBOR_TEST_LIVE=str(int(args.live)), PYTHONUTF8="1")
    result = subprocess.run(
        [sys.executable, str(here / f"v{i:02}.py")],
        cwd=root,
        env=env,
        capture_output=True,
        text=True,
        timeout=180,
    )
    print(
        f"{i:02} {'FAIL' if result.returncode else 'PASS'}\n{result.stdout}{result.stderr}",
        flush=True,
    )
    return result.returncode


with ThreadPoolExecutor(max_workers=2) as pool:
    runs = list(pool.map(run, args.checks or range(1, 21)))
print(f"{runs.count(0)}/{len(runs)} passed")
sys.exit(int(any(runs)))
