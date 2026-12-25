s = "41"
try:
    n = int(s)
except ValueError:
    print("invalid")
else:
    print(n + 1)
