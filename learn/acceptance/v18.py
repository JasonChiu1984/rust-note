import json, re, html, sqlite3
from pathlib import Path

repo = Path(__file__).resolve().parents[2]
h = repo / "interactive/harbor"
d = json.JSONDecoder().raw_decode(
    ((repo) / "learn/content.js").read_text().split("=", 1)[1]
)[0]
cases = json.loads((h / "modules/cases.json").read_text())


def plain(v):
    return html.unescape(re.sub("<[^>]*>", "", v))


n = c = e = 0
for i in range(7, 13):
    k = f"m{i:02}"
    x = d[k]
    p = x["parts"]
    assert len(x["q"]) == 5 and all(x["q"])
    for lang in ("src", "go", "py", "rs"):
        path = h / x["file"] if lang == "src" else h / f"modules/{k}/main.{lang}"
        lines = path.read_text().splitlines()
        rows = re.findall(
            rf'<div class="row(?: blank)?" id="{k}-{lang}-(\d+)">.*?<code>(.*?)</code><p>(.*?)</p></div>',
            p[lang],
            re.S,
        )
        assert len(rows) == len(lines), (k, lang, len(rows), len(lines))
        for j, (a, b, desc) in enumerate(rows, 1):
            assert int(a) == j and plain(b) == lines[j - 1] and plain(desc).strip(), (
                k,
                lang,
                j,
                plain(b),
                lines[j - 1],
            )
            n += 1
        if lang != "src":
            assert "常見錯誤與修正" in p[lang]
    mistakes = re.findall('<div class="mistake">(.*?)</div>', p["errors"], re.S)
    assert len(mistakes) >= 4 and all(
        "定位" in z and "修正與查驗" in z for z in mistakes
    )
    e += len(mistakes)
    for test, fn in re.findall(r"--test (\w+) (\w+)", p["errors"]):
        assert "fn " + fn + "(" in (h / f"tests/{test}.rs").read_text()
    assert len(re.findall("<tr>", p["compare"])) >= len(cases[k]) + 6
    for a, b, r in cases[k]:
        assert f"<code>{a}</code></td><td><code>{b}</code>" in p[
            "compare"
        ] and r in plain(p["compare"]), (k, a)
        c += 1
sql = lambda name: (h / f"src/{name}.sql").read_text()
for value in (0, 7):
    db = sqlite3.connect(":memory:")
    db.executescript("PRAGMA foreign_keys=ON;" + sql("schema"))
    if value:
        db.executescript(
            "insert into stock values ('A',10,0,0);insert into receipts values('r','A',10);insert into ledger values(7,'r','receive','A',10,0,0,100);"
        )
    db.executescript("BEGIN IMMEDIATE;" + sql("v2") + "COMMIT;")
    assert db.execute("select * from commit_ends").fetchall() == (
        [(7, 1)] if value else []
    )
audit = lambda: db.execute(sql("audit")).fetchall()
assert audit() == []
db.execute("update receipts set qty=9")
assert audit() == [("A",)]
db.executescript(
    """update receipts set qty=10;update stock set available=8,held=2;insert into ledger values(8,'o','held','A',-2,2,0,100);insert into orders values('o','{"lines":[{"sku":"A","qty":2},{"sku":"A","qty":2}]}',200,'held');"""
)
assert audit() == []
assert db.execute(
    "\n".join(sql("audit").splitlines()[:4])
    + ") SELECT id,sku,count(*) FROM lines GROUP BY id,sku HAVING COUNT(*)>1"
).fetchall() == [("o", "A", 2)]
print(n, c, e, "SQL OK")
boundary = (
    (h / "src/history.rs")
    .read_text()
    .split('"SELECT COALESCE((SELECT')[1]
    .split('"')[0]
)
query = "SELECT COALESCE((SELECT" + boundary
assert db.execute(query, (1,)).fetchone() == (0, 7)
db = sqlite3.connect(":memory:")
db.executescript(sql("schema") + sql("v2"))
for end in [1, 2, 4, 6]:
    db.execute("insert into commit_ends values(?,0)", (end,))
for arg, expected, _ in cases["m07"]:
    t, base = db.execute(query, (int(arg),)).fetchone()
    delta = [0, 0, 3, 1, -3, -1]
    assert base == 0 and f"{t} {sum(delta[: int(arg)])} {sum(delta[:t])}" == expected
print("history OK")
