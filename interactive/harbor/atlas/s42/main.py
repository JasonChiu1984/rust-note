def kind(value: object) -> str:
    match value:
        case int():
            return "count"
        case str():
            return "text"
        case _:
            return "other"


print(kind(7), kind("A"))
