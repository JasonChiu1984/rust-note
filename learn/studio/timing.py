"""Check all outputs before comparing live timings against the archived runs."""

import argparse
import csv
import json
import math
import statistics
from pathlib import Path

from audit import HERE, ITEMS, engine
from verify_audit import check_success, read


def summarize(times):
    ordered = sorted(times)
    return f"median {statistics.median(times):.2f}s p95 {ordered[math.ceil(0.95 * len(times)) - 1]:.2f}s total {sum(times):.2f}s"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    rows = read(args.logs)
    old = read([HERE / "executions.jsonl"])
    trials = sum(
        1
        for path in args.logs
        for line in path.read_text().splitlines()
        if json.loads(line)["phase"] == "base"
    )
    print(len(rows), "examples,", trials, "attempts")
    if set(rows) != set(ITEMS):
        raise SystemExit(
            f"Missing {sorted(ITEMS.keys() - rows.keys())}, extra {sorted(rows.keys() - ITEMS.keys())}"
        )
    records = []
    for key, item in ITEMS.items():
        row = rows[key]["base"]
        try:
            check_success(key, "base", row)
        except AssertionError as exc:
            raise SystemExit(f"{key}: {exc}") from exc
        records.append((key, engine(item), old[key]["base"]["seconds"], row["seconds"]))
    for backend in ["binder", "py", "go", "rs", "all"]:
        sample = [r for r in records if backend in (r[1], "all")]
        print(
            backend,
            len(sample),
            summarize([r[2] for r in sample]),
            "→",
            summarize([r[3] for r in sample]),
        )
    if args.csv:
        with args.csv.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["key", "engine", "previous_seconds", "current_seconds"])
            w.writerows(records)


if __name__ == "__main__":
    main()
