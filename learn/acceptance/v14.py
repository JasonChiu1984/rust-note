import re, html, json
from pathlib import Path

repo = Path(__file__).resolve().parents[2]
atlas = repo / "interactive/harbor/atlas"
site = repo
lessons = json.JSONDecoder().raw_decode(
    (site / "learn/content.js").read_text().split("const lessons=", 1)[1]
)[0]
variants = json.loads((atlas / "variants.json").read_text())
expected = json.loads((atlas / "expected.json").read_text())


def plain(s):
    return html.unescape(re.sub("<[^>]+>", "", s))


nlines = nchanges = 0
for i in range(1, 19):
    key = f"s{i:02}"
    item = lessons[key]
    p = item["parts"]
    assert (
        len(item["q"]) == 5
        and len(set(item["q"][1:4])) == 3
        and item["lead"]
        and "<p>" in p["compare"]
    ), key
    cases = [v for v in variants if v["group"] == i]
    notices = re.findall('<div class="notice">(.*?)</div>', p["quiz"], re.S)
    assert len(cases) == len(notices) > 0, key
    for j, lang in enumerate(("py", "go", "rs")):
        body = p[lang]
        path = [f"{key}/main.py", f"{key}/main.go", f"examples/{key}.rs"][j]
        src = (atlas / path).read_text()
        lines = re.findall(r"<i>(\d+)</i><code>(.*?)</code><p>(.*?)</p>", body, re.S)
        assert [plain(row[1]) for row in lines] == src.splitlines(), path
        assert all(
            int(num) == line and plain(note).strip()
            for line, (num, code, note) in enumerate(lines, 1)
        ), path
        assert path in body and body.count("<svg ") == 2 and "常見錯誤與修正" in body, (
            path
        )
        assert plain(re.search("<pre>(.*?)</pre>", body, re.S)[1]) == expected[i - 1], (
            path
        )
        nlines += len(lines)
        for case in cases:
            (block,) = [s for s in notices if case["title"] + "</b>" in s]
            codes = [plain(v) for v in re.findall("<code>(.*?)</code>", block, re.S)]
            old, new = case["patch"][j]
            assert codes[j * 2 : j * 2 + 2] == [old, new] and src.count(old) == 1, (
                path,
                case,
            )
            value = case["expected"]
            if isinstance(value, list):
                assert ("Python", "Go", "Rust")[j] + " " + value[j] in codes[-1], path
            else:
                assert (value or "空字串，僅一個換行") == codes[-1], path
            nchanges += 1
print("s01-s18, 54 sources, lines", nlines, "changes", nchanges)
