from pathlib import Path
import sqlite3
import sys

n = int(sys.argv[1])
db = sqlite3.connect(":memory:", isolation_level=None)
db.execute("PRAGMA foreign_keys=ON")
db.executescript(Path("../src/schema.sql").read_text(encoding="utf-8"))
db.execute("BEGIN IMMEDIATE")
db.execute("INSERT INTO stock VALUES('A',?,0,0)", (n,))
if n > 5:
    db.rollback()
else:
    db.execute("INSERT INTO receipts VALUES('r','A',?)", (n,))
    db.commit()
stocks = db.execute("SELECT COUNT(*) FROM stock").fetchone()[0]
docs = db.execute("SELECT COUNT(*) FROM receipts").fetchone()[0]
print(stocks, docs)
db.close()
