from bisect import bisect_right
import sys

if len(sys.argv) != 2 or len(sys.argv[1]) != 1 or sys.argv[1] not in "0123456789":
    raise SystemExit("expected one digit 0..9")
requested = int(sys.argv[1])
batches = ((0,), (0,), (3, 1), (-3, -1))
ends = [0]
deltas = []
for batch in batches:
    deltas.extend(batch)
    ends.append(len(deltas))

index = bisect_right(ends, requested)
through = ends[index - 1]
raw = sum(deltas[:requested])
committed = sum(deltas[:through])
print(through, raw, committed)
