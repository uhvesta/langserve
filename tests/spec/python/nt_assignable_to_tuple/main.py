# namedtuples assignability: a named tuple is a subtype of its tuple type
from typing import NamedTuple


class Pair(NamedTuple):
    a: int
    b: str


def take(t: tuple[int, str]) -> None: ...


def take_any(t: tuple[object, ...]) -> None: ...


take(Pair(1, "x"))
take_any(Pair(1, "x"))
x: tuple[str, str] = Pair(1, "x")  # ERROR first element is int
y: Pair = (1, "x")  # ERROR plain tuple is not Pair
