from dataclasses import dataclass


@dataclass
class Item:
    qty: int
    def add(self, n: int) -> None:
        self.qty += n


item = Item(3)
item.add(2)
print(item.qty)
