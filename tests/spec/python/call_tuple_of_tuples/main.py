from typing import Iterable, TypeVar

T = TypeVar("T")
def make(x: Iterable[T]) -> tuple[T, ...]: ...
def f(rs: list[tuple[str, int]]) -> tuple[tuple[str, int], ...]:
    a = make(rs)
#   ^ type: tuple[tuple[str, int], ...]
    b: tuple[tuple[int, int], ...] = tuple((k, k) for _, k in rs)
    c: tuple[tuple[int, int], ...] = make(rs)  # ERROR
    return tuple(rs)
