# generics type variables with an upper bound: members of the bound are usable, others are not
from typing import Sized, TypeVar

S = TypeVar("S", bound=Sized)


def longest(a: S, b: S) -> S:
    return a if len(a) >= len(b) else b


def bad(a: S) -> int:
    return a.upper()  # ERROR Sized has no upper


longest("a", "bb").upper()
longest([1], [2]).append(3)
longest(1, 2)  # ERROR int is not Sized
