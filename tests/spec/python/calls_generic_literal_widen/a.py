# generics: literal argument widened inside nested generic return type
from typing import Callable, Literal, TypeVar

T = TypeVar("T")
U = TypeVar("U")


def wrap(x: T) -> list[T]:
    return [x]


def apply(x: T, f: Callable[[T], U]) -> tuple[T, U]:
    return (x, f(x))


def main(x: Literal[1]) -> None:
    r1 = apply(1, wrap)
#   ^ type: variable r1: tuple[int, list[int]]
    r2 = wrap(1)
#   ^ type: variable r2: list[int]
    r3 = wrap(x)
#   ^ type: variable r3: list[Literal[1]]
