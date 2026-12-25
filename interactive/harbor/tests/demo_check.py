"""在新資料庫的服務旁執行。主動執行一次示範，避免 shell 管線吞掉錯誤。"""
import json
from pathlib import Path
import subprocess


def require(condition, reason):
    if not condition:
        raise SystemExit(reason)


demo = subprocess.run(
    ["sh", "demo.sh"], cwd=Path(__file__).resolve().parents[1],
    stdout=subprocess.PIPE, check=True, encoding="utf-8", timeout=30
)
a, b, hold, retry, sale, stock, events = map(json.loads, demo.stdout.splitlines())
require(a == dict(sku="A", available=10, held=0, sold=0), "check fresh A")
require(b == dict(sku="B", available=5, held=0, sold=0), "check fresh B")
require(type(hold.get("expires")) is int and hold["expires"] > 0, "missing expiry")
require(hold["request"] == dict(id="O1", ttl=300, lines=[
    dict(sku="A", qty=3), dict(sku="B", qty=1)
]), "unexpected canonical order")
require(hold == retry and hold["status"] == "held", "hold retry changed")
require(sale == {**hold, "status": "confirmed"}, "unexpected confirmation")
require(stock == dict(sku="A", available=7, held=0, sold=3), "incorrect A")
expected = [
    (1, "R1", "receive", "A", 10, 0, 0),
    (2, "R2", "receive", "B", 5, 0, 0),
    (3, "O1", "held", "A", -3, 3, 0),
    (4, "O1", "held", "B", -1, 1, 0),
    (5, "O1", "confirmed", "A", 0, -3, 3),
    (6, "O1", "confirmed", "B", 0, -1, 1),
]
require(hold["expires"] == events[2]["at"] + 300, "wrong ttl")
fields = ("seq", "reference", "kind", "sku", "available", "held", "sold")
actual = [tuple(row[field] for field in fields) for row in events]
require(actual == expected, f"unexpected ledger: {actual}")
print("HTTP demo OK")
