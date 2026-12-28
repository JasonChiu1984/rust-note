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
            "c31",
            "m01",
            "m08",
            "m09",
            "m10",
        }:
            entry["cloud"] = (
                "以目前檔案替換專案原檔，執行 cargo test --locked。其餘檔案沿用教材版本。"
            )
            if entry["lang"] == "rs":
                entry["cloud"] = (
                    "執行專案測試。修改後分開跑單元、整合與文件測試，略過獨立範例的連結。要一併建置範例，請用第 30 課的 verify.sh。"
                )
        if key in {"c27", "c28", "c29"}:
            entry["cloud"] = (
                "單獨執行這組測試 · cargo test --locked --test " + Path(name).stem
            )
        if key in {"c26", "c45"}:
            entry["cloud"] = (
                "在教室內啟動 Harbor，連到 127.0.0.1:3100 執行 "
                + name
                + "，結束後關閉服務。"
            )
        if key == "c30":
            entry["cloud"] = (
                "執行 verify.sh，依序檢查格式、Clippy、測試與範例。遇到第一個錯誤即停止。"
            )
        if key == "c41":
            entry["cloud"] = (
                "用同一批輸入逐列核對 Python、Go 與 Rust，輸出各批通過的筆數。"
            )
        if key == "m09rs":
            entry["cloud"] = (
                "傳入 SQLite 錯誤碼，檢查 Axum 實際回傳的 HTTP 狀態與錯誤訊息。"
            )
        if entry["lang"] == "go" and "go-sqlite3" in entry["code"]:
            entry["cloud"] = (
                "使用 CGO 與 SQLite 原生驅動。原始範例直接啟動預編譯版本，修改後執行 go run ./"
                + key[:3]
                + "，帶入上方參數。"
            )
    for topic in ("l04", "l05"):
        name = "devices/" + topic + ".py"
        items[topic + "net"] = {
            "path": name,
            "lang": "py",
            "cloud": "在教室內啟動 Modbus TCP 模擬站，讀取暫存器並顯示原始回覆與溫度。"
            if topic == "l04"
            else "以 asyncua 啟動 OPC UA 模擬站，透過回環網路讀取溫度、品質與來源時間。",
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
    bundle = {
        "items": items,
        "zone": (H / "atlas/zone.txt").read_text(),
        "files": {"go.mod": (H / "atlas/go.mod").read_text(), "other.txt": "A區\n"},
    }
    (out / "catalog.js").write_text(
        "const studioCatalog="
        + json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
        + ";\n"
    )
    print(
        len(items), "direct,", sum("cloud" in v for v in items.values()), "via Binder"
    )
