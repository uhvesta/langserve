# dataclasses order=True: comparison methods are synthesized
from dataclasses import dataclass


@dataclass(order=True)
class V:
    major: int


@dataclass
class U:
    major: int


V(1) < V(2)
sorted([V(2), V(1)])[0].major.bit_length()
U(1) == U(2)
U(1) < U(2)  # ERROR no ordering on U
V(1) < U(2)  # ERROR different dataclass
