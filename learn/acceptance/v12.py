import html, json, re, sqlite3
from pathlib import Path

repo = Path(__file__).resolve().parents[2]
root = repo
lessons = json.JSONDecoder().raw_decode(
    (root / "learn/content.js").read_text().split("=", 1)[1]
)[0]
src = repo / "interactive/harbor"


def plain(s):
    return html.unescape(re.sub("<[^>]*>", "", s))


code, notes = {}, {}
for i in range(15, 32):
    d = lessons[f"c{i}"]
    read = d["parts"]["read"]
    (pre,) = re.findall(r"<pre\b[^>]*>(.*?)</pre>", read, re.S)
    code[i] = plain(pre)
    notes[i] = plain(read.split("<pre")[0])
    assert code[i].rstrip() == (src / d["file"]).read_text().rstrip(), i
    assert len(set(d["q"])) == 5 and d["parts"]["map"] and d["parts"]["quiz"], i
for i, t in [
    (
        19,
        [
            "Immediate",
            "(self.clock)()",
            "work(&tx, now)?",
            "INSERT INTO commit_ends",
            "tx.commit()?",
        ],
    ),
    (
        21,
        [
            "sort_unstable_by",
            "load(tx, &req.id)",
            "available>=?",
            "Error::Shortage",
            "INSERT INTO orders",
        ],
    ),
    (22, ["through.min(high)", "self.events(cursor)", "e.seq > end", "checked_add"]),
    (28, ["cancelled.abort()", "503", "release.send", "200 => break"]),
]:
    start = code[i].index("fn write<") if i == 19 else 0
    for token in t:
        start = code[i].index(token, start) + len(token)
for i, test in [
    (23, "skip_after_slow_sweep"),
    (27, "rollback_all_lines"),
    (28, "distinguish_two_422_responses"),
    (29, "non_utf8_db_never_falls_back"),
]:
    assert test in notes[i] and f"fn {test}(" in code[i]
db = sqlite3.connect(":memory:")
db.executescript(code[18] + (src / "src/v2.sql").read_text())
assert db.execute("PRAGMA user_version").fetchone() == (2,)
db.execute("INSERT INTO stock VALUES('A',10,0,0)")
db.commit()
update = re.search(r'"(UPDATE stock SET available=available-.*?)"', code[21], re.S)[1]
db.execute("BEGIN IMMEDIATE")
assert [db.execute(update, (3, 3, k, 3)).rowcount for k in "AB"] == [1, 0]
db.rollback()
assert db.execute("SELECT available,held FROM stock").fetchone() == (10, 0)
print("17 lessons, code, test names, transaction ordering and SQLite rollback verified")
paused = [i for i, s in code.items() if "start_paused = true" in s]
assert paused == [23]
assert re.search("第 *23 *課|skip_after_slow_sweep|runtime.rs", notes[15]), (
    "c15 test-util should reference c23"
)
