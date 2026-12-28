from datetime import datetime, timedelta
import math
import sys

temps = []
rain = 0.0
last = None
for line in sys.stdin:
    hour, t, mm = line.split()
    temp, amount = float(t), float(mm)
    try:
        fmt = "%H:%M" if len(hour) == 5 else "%Y-%m-%dT%H:%M"
        point = datetime.strptime(hour, fmt)
        if point.strftime(fmt) != hour or point.minute != 0:
            raise ValueError
    except ValueError:
        raise ValueError("weather row") from None
    if last is not None and point - last != timedelta(hours=1):
        raise ValueError("weather row")
    if not math.isfinite(temp) or not math.isfinite(amount) or amount < 0:
        raise ValueError("weather row")
    last = point
    temps.append(temp)
    rain += amount
if not temps:
    raise ValueError("empty")
print(f"{len(temps)} h  {min(temps):.1f}–{max(temps):.1f} °C  {rain:.1f} mm")
