"""Validate and publish per-example review data without including browser credentials."""

import argparse
import csv
import json
import re
from pathlib import Path
from statistics import mean, median

from audit93 import audit, groups, previous

earlier = {
    r["review"]["key"]: r["review"]["trials"][3]
    for r in map(json.loads, (audit.HERE / "review.jsonl").read_text().splitlines())
}


def cargo(trial):
    if trial["engine"] != "Rust Playground":
        return ""
    match = re.search(r"Finished .*? in ([\d.]+)s", trial["err"])
    return float(match[1]) if match else ""


def validate(r):
    key = r["key"]
    assert key in previous and key in groups[r["group"] - 1]
    assert "failure" not in r
    trials = r["trials"]
    assert [t["phase"] for t in trials] == ["base"] * 3 + ["edit", "error"]
    for t in trials:
        assert t["key"] == key and t["seconds"] >= 0
        if t["phase"] == "error":
            audit.check_error(key, t)
        else:
            audit.check_success(key, t["phase"], t)
    assert r["median"] == median(t["seconds"] for t in trials[:3])
    assert r["prior_edit"] == float(previous[key]["edit"])
    assert r["prior_error"] == float(previous[key]["error"])
    assert earlier[key]["seconds"] == r["prior_edit"]
    base, edited = (
        ("WASI", {"WebSocket", "HTTP"})
        if r["group"] <= 10
        else ("WASI", {"Binder"})
        if r["group"] <= 16
        else ("Pyodide", {"Pyodide"})
        if r["group"] <= 19
        else ("Binder", {"WebSocket", "HTTP"})
    )
    assert all(t["transport"] == base for t in trials[:3])
    assert all(t["transport"] in edited for t in trials[3:])
    grade = r["grade"]
    assert len(grade["parts"]) == 5 and grade["note"]
    for mark, limit in zip(grade["parts"], [30, 20, 20, 20, 10], strict=True):
        assert isinstance(mark, int) and 0 <= mark <= limit
    edit = trials[3]
    error = trials[4]
    return {
        "key": key,
        "group": r["group"],
        "language": audit.ITEMS[key]["lang"],
        "base_service": trials[0]["transport"],
        "startup_s": r.get("startup", ""),
        "base1_s": trials[0]["seconds"],
        "base2_s": trials[1]["seconds"],
        "base3_s": trials[2]["seconds"],
        "base_median_s": r["median"],
        "edit_service": edit["transport"],
        "previous_edit_s": r["prior_edit"],
        "edit_s": edit["seconds"],
        "previous_cargo_s": cargo(earlier[key]),
        "cargo_s": cargo(edit),
        "stream_stdout_ms": edit["firstOutputMs"] or "",
        "previous_error_s": r["prior_error"],
        "error_s": error["seconds"],
        "jump_line": error["line"],
        "previous_score": int(previous[key]["latest_score"]),
        "score": sum(grade["parts"]),
        "comment": grade["note"],
    }


def build(root):
    for i, keys in enumerate(groups, 1):
        scores = json.loads((root / f"score{i}.json").read_text())
        assert set(scores) == set(keys)
        for k in keys:
            r = json.loads((root / "live" / (k + ".json")).read_text())
            assert r["key"] == k
            yield {**r, "grade": scores[k]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--publish-from", type=Path)
    args = cli.parse_args()
    path = audit.HERE / "review93.jsonl"
    output = audit.HERE / "scores93.csv"
    reports = (
        list(build(args.publish_from))
        if args.publish_from
        else list(map(json.loads, path.read_text().splitlines()))
    )
    rows = [validate(r) for r in reports]
    assert len(rows) == 93 and {r["key"] for r in rows} == set(previous)
    followups = [
        validate(json.loads(line))
        for line in (audit.HERE / "retest5.jsonl").read_text().splitlines()
    ]
    assert len(followups) == 5 and {row["key"] for row in followups} == set(groups[4])
    second = {row["key"]: row["score"] for row in followups}
    for row in rows:
        row["retest_score"] = second.get(row["key"], "")
        row["latest_score"] = second.get(row["key"], row["score"])
    latest = [row["latest_score"] for row in rows]
    print(
        "latest",
        len(latest),
        "mean",
        round(mean(latest), 2),
        "at least 99",
        sum(v >= 99 for v in latest),
    )
    if args.publish_from:
        path.write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in reports)
        )
        with output.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    with output.open() as f:
        assert list(csv.DictReader(f)) == [
            {k: str(v) for k, v in row.items()} for row in rows
        ]
    for name, group in [
        ("all", rows),
        ("Rust", rows[:48]),
        ("Go", rows[48:75]),
        ("Python", rows[75:89]),
        ("Native", rows[89:]),
    ]:
        print(
            name,
            len(group),
            "mean",
            round(mean(r["score"] for r in group), 2),
            "at least 99",
            sum(r["score"] >= 99 for r in group),
        )
        for phase in ["edit_s", "error_s", "cargo_s"]:
            if not all(
                isinstance(r[phase], float)
                and isinstance(r["previous_" + phase], float)
                for r in group
            ):
                continue
            print(
                phase,
                "median",
                median(r["previous_" + phase] for r in group),
                "->",
                median(r[phase] for r in group),
                "faster",
                sum(r[phase] < r["previous_" + phase] for r in group),
            )


if __name__ == "__main__":
    main()
