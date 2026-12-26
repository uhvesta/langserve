from typing import Literal

class P:
    up = 1
class Always:
    p: P | None = None
    def __bool__(self) -> Literal[True]:
        return True
class Maybe:
    p: P | None = None
    def __bool__(self) -> bool:
        return True
def f(a: Always | None, b: Maybe | None):
    x = a and a.p
    if x is not None:
        x.up
    y = b and b.p
    if y is not None:
        y.up  # ERROR
