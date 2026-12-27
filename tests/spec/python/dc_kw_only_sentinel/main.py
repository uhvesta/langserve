# dataclasses KW_ONLY: later fields are keyword-only and may lack defaults
from dataclasses import KW_ONLY, dataclass


@dataclass
class Item:
    name: str
    price: float = 1.0
    _: KW_ONLY
    sku: str
    qty: int = 1


Item("a", 2.0, sku="s")
Item("a", sku="s", qty=2)
Item("a", 2.0, "s")  # ERROR! sku is keyword only
Item("a")  # ERROR! missing sku
