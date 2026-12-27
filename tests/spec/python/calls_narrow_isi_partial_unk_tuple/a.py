# narrowing: isinstance against a tuple containing Unknown must not wipe a known variable to ?
from typing import Any


def f(x: int | str, unk: Any) -> None:
    allowed = (unk, int)
    if not isinstance(x, allowed):
        a = x
#       ^ type: variable a: int | str
        raise TypeError(a)
    b = x
#   ^ type: variable b: int | str
