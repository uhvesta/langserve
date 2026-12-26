# the parts of a union come in the order the code gives them, None and then literals set aside
from typing import Literal


class G:
    w = b""

    def __init__(self) -> None:
        self.w = 1

    def g(self):
        self.w = "a"

    def h(self):
        self.w = None


def f(g: G, x: str | float, y: float | str, m: Literal["b", "a"] | None, on: bool) -> None:
    a = g.w
    print(a)
         #^ type: bytes | int | str | None
    print(x, y)
         #^ type: str | float
            #^ type: float | str
    n = m
    print(n)
         #^ type: Literal['b', 'a'] | None
    z = [y] if on else x
    print(z)
         #^ type: list[float | str] | str | float
    u = x if on else [y]
    print(u)
         #^ type: str | float | list[float | str]
