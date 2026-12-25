from pathlib import Path
import sqlite3
import sys

n = int(sys.argv[1])
db = sqlite3.connect(":memory:", isolation_level=None)
db.execute("PRAGMA foreign_keys=ON")
db.executescript(Path("../src/schema.sql").read_text(encoding="utf-8"))
db.execute("INSERT INTO stock VALUES('A',10,0,0)")
db.execute("INSERT INTO receipts VALUES('r','A',?)", (n,))
db.execute("INSERT INTO ledger VALUES(1,'r','receive','A',10,0,0,100)")
audit = Path("../src/audit.sql").read_text(encoding="utf-8")
rows = db.execute(audit).fetchall()
print(",".join(row[0] for row in rows) or "balanced")
db.close()
