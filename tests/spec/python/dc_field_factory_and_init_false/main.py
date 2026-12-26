# dataclasses field specifiers: default_factory and init=False
from dataclasses import dataclass, field


@dataclass
class Bag:
    items: list[int] = field(default_factory=list)
    total: int = field(init=False, default=0)


Bag().items.append(1)
Bag([1, 2]).total.bit_length()
Bag(total=3)  # ERROR! total is not an init parameter
Bag(["a"])  # ERROR list of str


@dataclass
class Wrong:
    n: int = field(default="x")  # ERROR str default for int
