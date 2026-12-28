"""Build the same allow-list for the online editor and the private container."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
H = ROOT / "interactive/harbor"


def sources():
    data = json.JSONDecoder().raw_decode(
        (ROOT / "learn/content.js").read_text().split("=", 1)[1]
    )[0]
    cases = json.loads((H / "modules/cases.json").read_text())
    items = {}
    for k, d in data.items():
        i = int(k[1:])
        if d.get("file"):
            items[k] = {"path": d["file"]}
        if k.startswith("c"):
            if 32 <= i <= 40:
                items[k]["input"] = [
                    "A,3\nA,01\n茶,1\n",
                    "3 1\n3 6\n",
                    "3\n0\n4\n3\n9\n1\n",
                ][(i - 32) // 3]
            continue
        for lang in ("py", "go", "rs"):
            if k.startswith("s"):
                path = f"atlas/{k}/main{'_test' if i >= 50 and lang == 'go' else ''}.{lang}"
                if lang == "rs":
                    path = f"atlas/{'tests' if i >= 50 else 'examples'}/{k}.rs"
                items[k + lang] = {"path": path, "tests": i >= 50}
            else:
                items[k + lang] = {
                    "path": f"modules/{k}/main.{lang}",
                    "cases": cases[k],
                }
    for key, entry in items.items():
        name = entry["path"]
        entry["lang"] = name.split(".")[-1]
        entry["code"] = (H / name).read_text()
        if key in {
            "c15",
            "c16",
            "c23",
            "c24",
            "c25",
            "c26",
            "c27",
            "c28",
            "c29",
            "c30",
            "c31",
            "c41",
            "c45",
            "m01",
            "m08",
            "m09",
            "m10",
            "m09rs",
        }:
            entry["private"] = "需要 Harbor 工作區的相依套件、測試功能或子程序。"
        if entry["lang"] == "go" and "go-sqlite3" in entry["code"]:
            entry["private"] = (
                "這份 Go 程式需要 CGO 與 SQLite 原生驅動，官方 Go Playground 未啟用 CGO。"
            )
    for topic in ("l04", "l05"):
        name = "devices/" + topic + ".py"
        items[topic + "net"] = {
            "path": name,
            "lang": "py",
            "private": "需要本機回環網路。Modbus 讀取端與模擬站在同一容器內執行。"
            if topic == "l04"
            else "需要本機回環網路與 Python asyncua。模擬站只在容器內提供服務。",
            "code": (Path(__file__).parent / name).read_text(),
        }
    return items


if __name__ == "__main__":
    items = sources()
    paths = {k: v["path"] for k, v in items.items()}
    assert len(paths) == 248
    out = Path(__file__).parent
    (out / "paths.json").write_text(json.dumps(paths, indent=2) + "\n")
    inputs = [
        (out / "labs/list.html").read_text(),
        "2025-01-02 100.00\n2025-01-03 102.00\n2025-01-06 104.00\n",
        "08:00 21.2 0.0\n09:00 22.4 0.2\n10:00 23.1 1.5\n",
        "00 07 00 00 00 05 01 03 02 00 FD",
        "41 43 4B 46 1C 00 00 00 00 00 00 00 00 00 01 00 00 00 01 00 00 00 00 00 00 00 00 00",
    ]
    for i, sample in enumerate(inputs, 1):
        for lang in ("py", "go", "rs"):
            f = f"l{i:02}.{lang}"
            items[f"l{i:02}" + lang] = {
                "lang": lang,
                "path": "labs/" + f,
                "field": True,
                "input": sample,
                "code": (out / "labs" / f).read_text(),
            }
    bundle = {"items": items, "zone": (H / "atlas/zone.txt").read_text()}
    (out / "catalog.js").write_text(
        "const studioCatalog="
        + json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
        + ";\n"
    )
    print(
        len(items), "entries", sum("private" not in v for v in items.values()), "direct"
    )
