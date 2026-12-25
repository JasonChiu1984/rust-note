"""每個輸入行是獨立請求，格式為兩個 0 至 12 的十進位數。"""
import sys


def reserve(stock: list[int], demand: list[int]) -> bool:
    draft = stock.copy()
    for index, qty in enumerate(demand):
        if qty <= 0 or qty > draft[index]:
            return False
        draft[index] -= qty
    stock[:] = draft
    return True


for raw in sys.stdin:
    stock = [10, 5]
    alias = stock
    ok = reserve(stock, [int(n) for n in raw.split()])
    print("OK" if ok else "NO", *alias)
