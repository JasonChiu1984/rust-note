def next_id(raw: str) -> int:
    value = int(raw)
    return value + 1


for raw in ("7", "x"):
    try:
        print(next_id(raw))
    except ValueError:
        print("invalid")
