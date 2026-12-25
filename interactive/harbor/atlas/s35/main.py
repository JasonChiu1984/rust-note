from dataclasses import dataclass


@dataclass
class Item:
    sku: str
    qty: int


item = Item("A", 3)
print(f"{item.sku}={item.qty}")
