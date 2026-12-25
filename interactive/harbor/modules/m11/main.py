from pathlib import Path
import sqlite3
import sys

n = int(sys.argv[1])
db = sqlite3.connect(":memory:", isolation_level=None)
db.execute("PRAGMA foreign_keys=ON")
db.executescript(Path("../src/schema.sql").read_text(encoding="utf-8"))
if n > 0:
    db.execute("INSERT INTO stock VALUES('A',10,0,0)")
    db.execute("INSERT INTO receipts VALUES('r','A',10)")
    db.execute("INSERT INTO ledger VALUES(?,'r','receive','A',10,0,0,100)", (n,))
script = Path("../src/v2.sql").read_text(encoding="utf-8")
with db:
    db.executescript("BEGIN IMMEDIATE;\n" + script)
row = db.execute("SELECT COALESCE(MAX(seq),0) FROM commit_ends WHERE baseline=1").fetchone()
print(row[0])
db.close()
