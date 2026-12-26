# protocol recursive protocols and self types
from typing import Protocol, Self


class Comparable(Protocol):
    def __lt__(self, other: Self, /) -> bool: ...


def smallest[T: Comparable](xs: list[T]) -> T:
    best = xs[0]
    for x in xs:
        if x < best:
            best = x
    return best


class Ver:
    def __lt__(self, other: "Ver") -> bool:
        return True


class Opaque:
    pass


smallest([1, 2]).bit_length()
smallest([Ver()]) < Ver()
smallest([Opaque()])  # ERROR no __lt__
