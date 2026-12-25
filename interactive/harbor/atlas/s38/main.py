from typing import TypeVar
T = TypeVar("T")


def identity(value: T) -> T:
    return value


print(identity(7), identity("A"))
