from typing import NamedTuple

class M(NamedTuple):
    data: str
    size: int
new = tuple.__new__
def f() -> M:
    m: M
    m = new(M, ("a", 1))
    n: int = new(M, ("a", 1))  # ERROR
    return m
