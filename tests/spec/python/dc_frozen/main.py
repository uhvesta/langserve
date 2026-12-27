# dataclasses frozen: instances are read-only and freezing cannot mix
from dataclasses import dataclass


@dataclass(frozen=True)
class P:
    x: int


@dataclass
class Q:
    x: int


p = P(1)
p.x = 2  # ERROR frozen instance
q = Q(1)
q.x = 2


@dataclass
class Thawed(P):  # ERROR! non-frozen inherits frozen
    y: int = 0
