from dataclasses import dataclass


@dataclass
class Item:
    qty: int
    def doubled(self) -> int:
        return self.qty * 2


item = Item(3)
print(item.doubled())
