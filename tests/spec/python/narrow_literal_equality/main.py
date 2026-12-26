# narrowing: == and in narrow a Literal union
from typing import Literal, assert_never

Mode = Literal["r", "w", "a"]


def f(m: Mode) -> int:
    if m == "r":
        return 1
    elif m in ("w",):
        return 2
    elif m == "a":
        return 3
    else:
        assert_never(m)


def g(m: Mode) -> None:
    if m != "r" and m != "w":
        only: Literal["a"] = m
    else:
        rest: Literal["r"] = m  # ERROR may be w
