# dataclasses hashing: eq=True without frozen still allows frozen or identity classes in sets
from dataclasses import dataclass


@dataclass
class Mutable:
    a: int


@dataclass(frozen=True)
class Frozen:
    a: int


@dataclass(eq=False)
class ById:
    a: int


ok: set[object] = {Frozen(1), ById(1)}
Mutable(1) == Mutable(2)
