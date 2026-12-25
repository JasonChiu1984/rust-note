import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("expected one action@time")
command = re.fullmatch(r"(confirm|expire)@([1-9][0-9]{2})", sys.argv[1])
if command is None:
    raise SystemExit("expected confirm@NNN or expire@NNN, 100..999")
action, seconds = command.groups()
now = int(seconds)
expires = 160
match action:
    case "confirm" if now < expires:
        print("Confirmed")
    case "expire" if now >= expires:
        print("Expired")
    case _:
        print("Conflict")
