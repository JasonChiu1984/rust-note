import json, re, html
from pathlib import Path

root = Path(__file__).resolve().parents[2]
base = root
js = (base / "learn/content.js").read_text()


def data(key):
    return json.JSONDecoder().raw_decode(js.split("const " + key + "=", 1)[1])[0]


lessons, hints = data("lessons"), data("hints")


def plain(s):
    return html.unescape(re.sub("<[^>]+>", "", s.replace("<br>", "\n"))).strip()


answers = [
    "--locked",
    "170",
    "sku、count、saved",
    "[4, 4]",
    "欄位各自擁有的 String",
    "列出所有變體的 match",
    "Parse",
    "指向既有 3 的可變參照",
    "允許 P 是 dyn Policy",
    "FnOnce",
    "同一把鎖涵蓋檢查及扣減",
    "得到帶回 4 的 SendError",
    "2",
    "拒絕未知欄位",
    "InvalidData，訊息為 row 2",
]
outputs = [
    "",
    "Some(1000)",
    "TEA-01 × 3",
    "[4, 4]",
    "北區 → TEA",
    "Ok(Open(5))",
    "Ok(8)",
    '[("A", 7)]',
    "[2, 3]",
    "[4, 5]",
    "left=1 sold=4",
    "total=10",
    "3 → true\n4 → false",
    '{"sku":"A","qty":0}',
    "15",
]
for i, ans in enumerate(answers):
    k = f"c{i}"
    d = lessons[k]
    a = d["parts"]["read"]
    q = d["q"]
    assert q[1] == ans and len(set(q[1:4])) == 3 and q[4] and hints[k].strip(), k
    if not i:
        assert "cargo fetch --locked" in a and "s.chars().count()" in a
        continue
    name = f"e{i:02}"
    assert (
        d["file"] == f"examples/{name}.rs"
        and f"cargo run --locked --example {name}" in a
    ), k
    src = (root / "interactive/harbor" / d["file"]).read_text().strip()
    assert plain(re.search('<pre class="src".*?</pre>', a, re.S)[0]) == src, k
    assert plain(re.search("執行輸出　<code>(.*?)</code>", a, re.S)[1]) == outputs[i], k
    assert (
        all(t in a for t in ["Python", "Go", "Rust"]) and "練習" in d["parts"]["quiz"]
    ), k
    if i == 2:
        assert src.splitlines()[7:9] == [
            "    let saved = count;",
            "    let sku = label(raw);",
        ]
print(
    "c0–14: 15 answer keys + hints, 14 source listings, outputs, exercises and comparisons OK"
)
