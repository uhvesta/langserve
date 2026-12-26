# typeddict subtyping: a read-only item is covariant and may be overridden
from typing import ReadOnly, TypedDict


class Source(TypedDict):
    val: ReadOnly[float]


class IntSource(TypedDict):
    val: int


class Child(Source):
    val: bool


def use(s: Source) -> float:
    return s["val"]


def f(i: IntSource, c: Child) -> None:
    use(i)
    use(c)
    c["val"] = False
    c["val"] = 1  # ERROR int for bool
