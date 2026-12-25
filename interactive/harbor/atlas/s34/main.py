def apply(fn, n: int) -> int:
    return fn(n)


print(apply(lambda x: x + 1, 7))
