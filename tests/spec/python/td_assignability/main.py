# typeddict subtyping: structural, invariant for mutable items
from typing import Mapping, TypedDict


class Wide(TypedDict):
    x: int | None


class Narrow(TypedDict):
    x: int


class More(TypedDict):
    x: int
    y: str


def wide(w: Wide) -> None: ...


def narrow(n: Narrow) -> None: ...


def as_dict(d: dict[str, int]) -> None: ...


def as_mapping(m: Mapping[str, object]) -> None: ...


def f(n: Narrow, m: More) -> None:
    narrow(m)
    as_mapping(m)
    wide(n)  # ERROR mutable item must be identical
    as_dict(n)  # ERROR typeddict is not a dict
