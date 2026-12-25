"""一行一筆 SKU,qty。成功時轉為標準字串，否則回報第一個錯誤。"""
import re
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Line:
    sku: str
    qty: int


def parse(row: str) -> Line:
    sku, sep, digits = row.partition(",")
    if not sep or "," in digits:
        raise ValueError("shape")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", sku):
        raise ValueError("sku")
    if not re.fullmatch(r"[1-9][0-9]{0,6}", digits) or int(digits) > 1_000_000:
        raise ValueError("qty")
    return Line(sku, int(digits))


for raw in sys.stdin:
    try:
        item = parse(raw.removesuffix("\n"))
    except ValueError as error:
        print(f"ERR {error}")
    else:
        print(f"OK {item.sku} {item.qty}")
