from dataclasses import dataclass
import sys


@dataclass(frozen=True)
class Report:
    requested: int
    through: int


n = int(sys.argv[1])
report = Report(n, min(n, 2))
print(report.requested, report.through)
