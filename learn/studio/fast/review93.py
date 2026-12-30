"""Validate and publish per-example review data without including browser credentials."""

import argparse
import csv
import json
from pathlib import Path
from statistics import mean, median

from audit93 import audit, groups, previous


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
        for phase in ["edit_s", "error_s"]:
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
