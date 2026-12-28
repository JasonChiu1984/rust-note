from datetime import date as Day
import math
import sys

prices = []
last = ""
for line in sys.stdin:
    date, price = line.split()
    try:
        if Day.fromisoformat(date).isoformat() != date:
            raise ValueError
    except ValueError:
        raise ValueError("date or price") from None
    value = float(price)
    if date <= last or not math.isfinite(value) or value <= 0:
        raise ValueError("date or price")
    last = date
    prices.append(value)
if len(prices) < 3:
    raise ValueError("need 3 closes")
change = 100 * (prices[-1] / prices[-2] - 1)
print(f"{last}  Δ {change:.2f}%  MA3 {sum(prices[-3:])/3:.2f}")
