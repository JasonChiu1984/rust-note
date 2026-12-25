stock = {"A": 0}
for key in ("A", "B"):
    print(stock.get(key, "missing"))
