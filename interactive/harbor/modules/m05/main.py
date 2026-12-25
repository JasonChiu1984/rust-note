import sys

if len(sys.argv) != 2:
    raise SystemExit("expected rN or nN")
token = sys.argv[1]
if len(token) != 2 or token[0] not in "rn" or token[1] not in "0123456789":
    raise SystemExit("expected rN or nN")
key, qty = token[0], int(token[1])
receipts = {"r": 5}
deltas = [receipts["r"], -3]

if qty == 0:
    state = "invalid"
elif key in receipts and receipts[key] != qty:
    state = "reused"
else:
    if key not in receipts:
        receipts[key] = qty
        deltas.append(qty)
    state = "ok"
print(state, sum(deltas), len(deltas))
