from pathlib import Path
import json, re, html, subprocess, sys

root = Path(__file__).resolve().parents[2]
atlas = root / "interactive/harbor/atlas"
site = root
data = json.JSONDecoder().raw_decode(
    (site / "learn/content.js").read_text().split("=", 1)[1]
)[0]


def plain(x):
    return html.unescape(re.sub("<[^>]+>", "", x.replace("<br>", "\n")))


def check(py, expected):
    result = subprocess.run(
        [sys.executable, "-I", "-"],
        text=True,
        input=py,
        capture_output=True,
        check=True,
        timeout=4,
    )
    assert result.stdout == expected + "\n", (s, result.stdout, expected)


count = 0
for n in range(19, 39):
    s = f"s{n}"
    row = data[s]
    p = row["parts"]
    assert (
        len(set(row["q"])) == 5
        and len(p["compare"]) > 90
        and "對讀 Harbor" in p["compare"]
    )
    src = {}
    for lang, path in zip(
        ["py", "go", "rs"], [f"{s}/main.py", f"{s}/main.go", f"examples/{s}.rs"]
    ):
        code = p[lang]
        lines = re.findall(r"<i>\d+</i><code>(.*?)</code><p>(.+?)</p>", code)
        src[lang] = "\n".join(plain(x) for x, _ in lines) + "\n"
        assert src[lang] == (atlas / path).read_text(), (s, lang)
        assert code.count("<svg ") == 2 and "常見錯誤與修正" in code
        out = plain(re.search("<pre>(.*?)</pre>", code, re.S)[1])
        if lang == "py":
            expect = out
            check(src[lang], out)
        assert out == expect, (s, lang)
    edits = re.findall('<div class="notice">(.*?)</div>', p["quiz"], re.S)
    assert edits
    for edit in edits:
        parts = list(map(plain, re.findall("<code>(.*?)</code>", edit, re.S)))
        assert len(parts) == 7, (s, parts)
        for i, lang in enumerate(src):
            old, new = parts[2 * i : 2 * i + 2]
            assert src[lang].count(old) == 1 and new != old, (s, lang, old)
            if lang == "py":
                out = parts[-1].replace("空字串，僅一個換行", "")
                if out.startswith("（↵"):
                    out = out.splitlines()[1].removeprefix("Python ")
                check(src[lang].replace(old, new.replace("刪除此段", "")), out)
        count += 1
print(
    "60 sources, 20 quizzes, 20 migration notes,",
    count,
    "changes across 3 languages, Python outputs OK",
)
