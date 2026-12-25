import sqlite3
import sys
from contextlib import closing


class Shortage(Exception):
    pass


def hold(db, qty):
    try:
        with db:
            for sku, n in (("A", 3), ("B", qty)):
                result = db.execute(
                    "UPDATE stock SET a=a-?, h=h+? WHERE sku=? AND a>=?",
                    (n, n, sku, n),
                )
                if result.rowcount == 0:
                    raise Shortage(sku)
    except Shortage:
        return "shortage"
    return "held"


if len(sys.argv) != 2 or len(sys.argv[1]) != 1 or sys.argv[1] not in "123456789":
    raise SystemExit("expected 1..9")
with closing(sqlite3.connect(":memory:", autocommit=False)) as db:
    db.execute("CREATE TABLE stock(sku TEXT PRIMARY KEY, a INTEGER, h INTEGER)")
    db.execute("INSERT INTO stock VALUES ('A',5,0),('B',4,0)")
    db.commit()
    state = hold(db, int(sys.argv[1]))
    a, b = db.execute("SELECT a FROM stock ORDER BY sku")
    print(state, a[0], b[0])
