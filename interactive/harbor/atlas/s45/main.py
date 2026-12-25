from pathlib import Path
text = Path("zone.txt").read_text(encoding="utf-8")
print(text, end="")
