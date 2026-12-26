# literal type inference: a mutable binding widens, a final one keeps the literal
from typing import Final, Literal


def need(x: Literal["a"]) -> None: ...


A: Final = "a"
need(A)
need("a")


def f(s: str) -> None:
    need(s)  # ERROR str is not Literal


def g() -> None:
    items = ["a"]
    items.append("b")
    n = 3
    n = 4
    n.bit_length()
    need(items[0])  # ERROR list elements are str
