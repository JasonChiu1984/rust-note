from pathlib import Path
import sqlite3
import sys

n = int(sys.argv[1])
db = sqlite3.connect(":memory:", isolation_level=None)
db.execute("PRAGMA foreign_keys=ON")
db.executescript(Path("../src/schema.sql").read_text(encoding="utf-8"))
try:
    db.execute("INSERT INTO stock VALUES('A',?,2,1)", (n,))
except sqlite3.IntegrityError as err:
    if err.sqlite_errorname != "SQLITE_CONSTRAINT_CHECK":
        raise
    print("reject")
else:
    print("accept")
db.close()
