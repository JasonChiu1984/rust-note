import re
import sys


def parse(text: str) -> str:
    args = iter(text.split(","))
    command = next(args)
    if command in ("snapshot", "committed"):
        seq = next(args, None)
        if seq is None:
            return "usage"
        if not re.fullmatch(r"[+-]?[0-9]+", seq):
            return "sequence"
        value = int(seq, 10)
        if not -(2**63) <= value < 2**63:
            return "sequence"
        result = f"{command} {value}"
    elif command in ("audit", "sweep", "upgrade"):
        result = command
    else:
        return "usage"
    return result if next(args, None) is None else "usage"


_, text = sys.argv
print(parse(text))
