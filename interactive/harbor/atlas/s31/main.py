counts: dict[str, int] = {}
for key in ["A", "B", "A"]:
    counts[key] = counts.get(key, 0) + 1


print(counts["A"])
