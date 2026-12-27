# dataclasses frozen: a frozen class cannot inherit a non-frozen one
from dataclasses import dataclass


@dataclass
class Base:
    x: int


@dataclass(frozen=True)
class Child(Base):  # ERROR! frozen inherits non-frozen
    y: int
