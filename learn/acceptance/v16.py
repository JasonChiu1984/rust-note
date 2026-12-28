import html, json, re, sys
from pathlib import Path

repo = Path(__file__).resolve().parents[2]
atlas = repo / "interactive/harbor/atlas"
site = repo
data = json.JSONDecoder().raw_decode(
    (site / "learn/content.js").read_text().split("=", 1)[1]
)[0]


def plain(x):
    return html.unescape(re.sub("<[^>]*>", "", x.replace("<br>", "\n")))


sys.dont_write_bytecode = True
sys.path.insert(0, str(atlas))
from verify import command

answers = json.loads((atlas / "expected.json").read_text())
variants = json.loads((atlas / "variants.json").read_text())
count = 0
for i in range(39, 52):
    s = f"s{i}"
    d = data[s]
    p = d["parts"]
    assert len(set(d["q"])) == 5 and "對讀 Harbor" in p["compare"]
    src = []
    paths = [
        s + "/main.py",
        s + ("/main.go" if i < 50 else "/main_test.go"),
        ("examples/" if i < 50 else "tests/") + s + ".rs",
    ]
    for k, l, path in zip(["py", "go", "rs"], ["Python", "Go", "Rust"], paths):
        c = p[k]
        lines = re.findall(r"<i>(\d+)</i><code>(.*?)</code><p>(.+?)</p>", c)
        src.append((atlas / path).read_text())
        assert [plain(b) for a, b, e in lines] == src[-1].splitlines(), (s, k)
        assert "常見錯誤與修正" in c and c.count("<svg ") == 2
        cmd = " ".join(command(i, l)).replace(sys.executable, "python3")
        assert f"<code>{cmd}</code>" in c, (s, cmd)
        out = plain(re.search("<pre>(.*?)</pre>", c, re.S)[1])
        assert out == (
            answers[i - 1]
            if i < 50
            else f"找到 {i - 49} 項測試，全部通過，沒有略過項目。"
        )
    cases = [v for v in variants if v["group"] == i]
    edits = re.findall('<div class="notice">(.*?)</div>', p["quiz"], re.S)
    assert len(edits) == len(cases) > 0
    for v, c in zip(cases, edits):
        parts = list(map(plain, re.findall("<code>(.*?)</code>", c, re.S)))
        assert parts[:-1] == sum(v["patch"], []), (s, parts)
        for a, (b, e) in zip(src, v["patch"]):
            assert a.count(b) == 1 and b != e
        y = v["expected"]
        if isinstance(y, list):
            assert [
                a.split(" ", 1)[1].replace(" ↵ ", "\n")
                for a in parts[-1].splitlines()[1:]
            ] == y
        elif y == "FAIL":
            assert "非零" in parts[-1]
        else:
            assert y == parts[-1], (s, parts[-1])
        count += 1
print(
    "39 sources and commands, 13 quizzes,",
    count,
    "three-language edits and outcomes OK",
)
