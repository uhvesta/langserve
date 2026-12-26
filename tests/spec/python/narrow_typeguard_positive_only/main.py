# narrowing TypeGuard: narrows only the positive branch
from typing import TypeGuard


def is_strs(v: list[object]) -> TypeGuard[list[str]]:
    return all(isinstance(x, str) for x in v)


def f(v: list[object]) -> None:
    if is_strs(v):
        v[0].upper()
    else:
        v[0].upper()  # ERROR not narrowed in else


class Checker:
    def positive(self, v: int | str) -> TypeGuard[int]:
        return isinstance(v, int)


def g(x: int | str) -> None:
    if Checker().positive(x):
        x.bit_length()
    x.bit_length()  # ERROR may be str
