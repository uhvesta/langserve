# narrowing: callable() and type() is comparisons
from typing import Callable


def f(x: int | Callable[[], str]) -> str:
    if callable(x):
        return x().upper()
    return str(x.bit_length())


def g(x: int | str) -> None:
    if type(x) is str:
        x.upper()


def h(cls: type[int] | type[str]) -> None:
    if issubclass(cls, str):
        cls.upper
    else:
        cls.bit_length
