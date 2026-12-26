# literal interactions: literal bool and int are subtypes of their classes
from typing import Literal


def f(a: Literal[3], b: Literal["x"], flag: Literal[True]) -> None:
    n: int = a
    s: str = b
    bb: bool = flag
    i: int = flag
    a.bit_length()
    b.upper()
    t = (1, "two", b"three")
    t[a - 3].bit_length()
    bad: Literal[4] = a  # ERROR 3 is not 4
