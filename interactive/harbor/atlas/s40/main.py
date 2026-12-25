def positive(n: int) -> int:
    if n <= 0:
        raise ValueError("invalid")
    return n


for n in (3, 0, 2):
    try:
        print(positive(n))
    except ValueError as err:
        print(err)
