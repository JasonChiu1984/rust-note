import re, html, json, sqlite3, subprocess, sys
from pathlib import Path

repo = Path(__file__).resolve().parents[2]
root = repo / "interactive/harbor"
site = repo
content = (site / "learn/content.js").read_text()
lessons, hints = [
    json.JSONDecoder().raw_decode(content.split("const " + x + "=", 1)[1])[0]
    for x in ("lessons", "hints")
]
answers = [
    "sku",
    "1,2",
    "+1",
    "第一格也少 1",
    "同一物件",
    "Copy",
    "3",
    "協調者",
    "不會",
    "第二項失敗",
    "未必",
    "核對憑證",
    "持久資料相同",
    "六列流水",
    "同一退貨識別碼",
]
for i, a in enumerate(answers, 32):
    key = "c" + str(i)
    d = lessons[key]
    q, correct, b, c, why = d["q"]
    assert hints[key] and why and q and a in correct and len({correct, b, c}) == 3, key
    read = d["parts"]["read"]
    if i == 46:
        assert all(t in read for t in ["Reused", "51 張單", "檢查點", "SQL", "備份"])
        continue
    snippet = re.search(r'<pre class="src"[^>]*>(.*?)</pre>', read, re.S)[1]
    assert (
        html.unescape(re.sub("<[^>]*>", "", snippet)).strip()
        == (root / d["file"]).read_text().strip()
    ), key
    assert d["parts"]["map"] and d["parts"]["quiz"]
    if i < 41:
        assert ["ERR qty", "NO 10 5", "NO 7"][int((i - 32) / 3)] in read
import ast, itertools

# The original migration script builds all three languages on import.
# Load only its fixture generator from the local project.
source = root / "migration/verify.py"
cases_node = next(
    fn
    for fn in ast.parse(source.read_text()).body
    if isinstance(fn, ast.FunctionDef) and fn.name == "cases"
)
scope = {"itertools": itertools}
exec(
    compile(ast.Module(body=[cases_node], type_ignores=[]), str(source), "exec"), scope
)
cases = scope["cases"]
groups = list(cases())
assert [len(p) for _, p in groups] == [28, 169, 6, 64, 3, 2, 0]
assert len(groups[0][1][-2][0].encode()) == 4096 and groups[0][1][-1][1] == "OK B 42"
assert ("1 0", "NO 10 5") in groups[1][1]
for name, pairs in groups:
    raw = "".join(s + "\n" for s, _ in pairs)
    assert subprocess.check_output(
        [sys.executable, root / f"migration/{name}.py"], input=raw, text=True, timeout=5
    ).splitlines() == [x for _, x in pairs]
db = sqlite3.connect(":memory:")
db.executescript("""CREATE TABLE ledger(seq INTEGER PRIMARY KEY,reference,kind,sku,da,dh,ds);
CREATE TABLE stock(sku,available,held,sold); CREATE TABLE orders(id,status,request); CREATE TABLE receipts(id,sku,qty);
INSERT INTO ledger VALUES(1,'R','receive','A',10,0,0),(2,'T','receive','B',5,0,0);
INSERT INTO receipts VALUES('R','A',10),('T','B',5); INSERT INTO stock VALUES('A',10,0,0),('B',5,0,0);""")
db.executescript((root / "src/v2.sql").read_text())
assert db.execute("SELECT * FROM commit_ends").fetchall() == [(2, 1)]
audit = (root / "src/audit.sql").read_text()
assert db.execute(audit).fetchall() == []
db.execute("UPDATE receipts SET qty=11 WHERE id='R'")
assert db.execute(audit).fetchall() == [("A",)]
print(
    "c32–46 15 quizzes, 14 source matches, 272 Python output rows, v2 + receipts audit passed"
)
