def quote(known: bool) -> int | None:
    return 0 if known else None


for known in (True, False):
    price = quote(known)
    print(price if price is not None else "none")
