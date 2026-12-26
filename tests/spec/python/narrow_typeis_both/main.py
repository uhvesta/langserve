# narrowing TypeIs: narrows both branches
from typing import TypeIs


def is_str(v: object) -> TypeIs[str]:
    return isinstance(v, str)


def f(x: int | str) -> None:
    if is_str(x):
        x.upper()
    else:
        x.bit_length()


def g(x: int | str | bytes) -> None:
    if not is_str(x):
        x.upper()  # ERROR int has no upper
        return
    x.upper()


def bad(x: int) -> TypeIs[str]:  # ERROR str not assignable to int
    return False
