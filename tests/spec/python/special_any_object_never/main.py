# special types: Any is bidirectional, object is not, Never accepts nothing
from typing import Any, Never


def f(a: Any, o: object) -> None:
    x: int = a
    a.anything.at.all()
    y: int = o  # ERROR object is not int
    o.foo  # ERROR object has no foo


def g(n: Never) -> int:
    return n


def h() -> None:
    g(1)  # ERROR nothing is assignable to Never
