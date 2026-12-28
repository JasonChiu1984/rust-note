"""Check source fingerprints, shipped artifacts, test outputs and timing tables offline."""

import csv
import gzip
import hashlib
import json
from statistics import mean, median

from audit97 import HERE, ITEMS, baseline, check_error, check_success, groups, native


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify():
    manifest = json.loads((HERE / "manifest.js").read_text().split("=", 1)[1][:-2])
    assert set(manifest["entries"]) == set(baseline)
    assert digest((HERE.parent / "catalog.js").read_bytes()) == manifest["catalog"]
    for key, (kind, sha) in manifest["entries"].items():
        assert digest(ITEMS[key]["code"].encode()) == sha, key
        if kind not in {"native", "python"}:
            assert kind in manifest["binaries"]
    for sha in manifest["binaries"].values():
        data = gzip.decompress((HERE / "bin" / (sha + ".gz")).read_bytes())
        assert digest(data) == sha and data.startswith(b"\0asm"), sha
    rows = list(csv.DictReader((HERE / "results.csv").read_text().splitlines()))
    records = list(map(json.loads, (HERE / "review.jsonl").read_text().splitlines()))
    assert len(rows) == len(records) == len(baseline) == 97
    assert {r["key"] for r in rows} == set(baseline)
    scores = []
    for r, d in zip(rows, records, strict=True):
        k = r["key"]
        assert k in groups[d["group"] - 1] and int(r["group"]) == d["group"]
        assert float(r["baseline"]) == baseline[k] == d["review"]["baseline"]
        assert int(r["score"]) == d["score"]
        assert int(r["latest_score"]) == d.get(
            "isolated_score", d.get("second_score", d["score"])
        )
        scores.append(int(r["latest_score"]))
        for name in ["review", "retest"]:
            if name not in d:
                continue
            tests = d[name]["trials"]
            assert d[name]["key"] == k
            assert [t["phase"] for t in tests] == ["base"] * 3 + ["edit", "error"]
            for t in tests:
                assert t["key"] == k
                if t["phase"] == "error":
                    check_error(k, t)
                else:
                    check_success(k, t["phase"], t)
            assert median(t["seconds"] for t in tests[:3]) == d[name]["median"]
        assert float(r["review_median"]) == d["review"]["median"]
        assert float(r["edit"]) == d["review"]["trials"][3]["seconds"]
        assert float(r["error"]) == d["review"]["trials"][4]["seconds"]
        if "retest" in d:
            assert float(r["retest_median"]) == d["retest"]["median"]
            assert int(r["retest_score"]) == d["second_score"]
        for name in ["parallel", "solo", "isolated"]:
            if name == "isolated" and name not in d:
                continue
            test = d[name]
            assert test["key"] == k and len(test["times"]) == 3
            assert float(r[name + "_median"]) == test["median"] == median(test["times"])
            if k in native:
                assert test["engine"] == (
                    "Binder" if name == "parallel" else "Rust Playground"
                )
    print(
        len(rows),
        "lessons,",
        len(manifest["binaries"]),
        "modules,",
        len(groups),
        "groups",
    )
    print("Mean", round(mean(scores), 2), "at least 99:", sum(x >= 99 for x in scores))
    for ref in ["prior_round", "baseline"]:
        print(
            ref,
            "faster on default routes:",
            sum(float(r["solo_median"]) < float(r[ref]) for r in rows),
        )


if __name__ == "__main__":
    verify()
