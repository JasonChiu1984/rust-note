from pathlib import Path
import json, re, html, sqlite3

root = Path(__file__).resolve().parents[2]
modules = root / "interactive/harbor/modules"
site = root
data = json.JSONDecoder().raw_decode(
    (site / "learn/content.js").read_text().split("=", 1)[1]
)[0]
cases = json.loads((modules / "cases.json").read_text())


def plain(x):
    return html.unescape(re.sub("<[^>]+>", "", x))


total = errors = count = 0
for i in range(1, 7):
    m = f"m{i:02d}"
    row = data[m]
    p = row["parts"]
    assert len(set(row["q"])) == 5 and p["compare"].count("data-command=") == 3
    for tab in ("src", "py", "go", "rs"):
        t = p[tab]
        file = re.search('data-file="(.*?)"', t)[1]
        lines = re.findall(
            'class="line-index">(\\d+)</a><code>(.*?)</code><p>(.*?)</p>', t, re.S
        )
        expect = (modules / file).read_text().splitlines()
        assert len(lines) == len(expect), (m, file, len(lines), len(expect))
        for k, (n, src, note) in enumerate(lines):
            assert (
                int(n) == k + 1 and plain(src) == expect[k] and plain(note).strip()
            ), (file, n, src, expect[k])
        total += len(lines)
        if tab != "src":
            assert "常見錯誤與修正" in t
        if file.endswith(".sql"):
            schema = "\n".join(plain(v) for _, v, _ in lines)
    e = p["errors"]
    n = e.count('class="mistake"')
    assert n >= 4 and e.count("<strong>定位</strong>") == e.count("修正與查驗") == n
    errors += n
    rows = re.findall(
        "<tr><td><code>(.*?)</code></td><td><code>(.*?)</code></td><td>(.*?)</td></tr>",
        p["compare"],
    )
    assert [list(map(plain, r)) for r in rows] == cases[m], m
    count += len(rows)
db = sqlite3.connect(":memory:", isolation_level=None)
db.execute("PRAGMA foreign_keys=ON")
db.executescript(schema)


def reject(stmt, code):
    try:
        db.execute(stmt)
    except sqlite3.IntegrityError as e:
        assert e.sqlite_errorname == "SQLITE_CONSTRAINT_" + code
    else:
        raise AssertionError(stmt)


db.execute("INSERT INTO stock VALUES ('A',999999997,2,1)")
reject("UPDATE stock SET available=available+1", "CHECK")
reject("INSERT INTO receipts VALUES ('r','B',1)", "FOREIGNKEY")
event = "INSERT INTO ledger VALUES (NULL,'o','held','A',-1,1,0,100)"
db.execute(event)
reject(event, "UNIQUE")
for sql in ["DELETE FROM ledger", "UPDATE ledger SET at=1"]:
    reject(sql, "TRIGGER")
db.execute("PRAGMA user_version=2")
try:
    db.executescript(schema)
except sqlite3.OperationalError as e:
    assert "ledger_no_update already exists" in str(e)
else:
    raise AssertionError("schema rerun")
assert db.execute("PRAGMA user_version").fetchone() == (1,)
print("m01–06", total, "annotated lines,", count, "cases,", errors, "diagnoses, SQL OK")
