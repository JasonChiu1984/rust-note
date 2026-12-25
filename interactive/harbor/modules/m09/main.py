from http import HTTPStatus
import sqlite3
import sys

_, text = sys.argv
raw = int(text, 10)
if not 1 <= raw <= 65535:
    raise ValueError("code out of range")
primary = raw & 0xFF
if primary in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
    status = HTTPStatus.SERVICE_UNAVAILABLE
    message = "busy"
else:
    status = HTTPStatus.INTERNAL_SERVER_ERROR
    message = "internal failure"
print(status.value, message)
