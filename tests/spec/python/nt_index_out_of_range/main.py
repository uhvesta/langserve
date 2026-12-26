# tuples / namedtuples: a constant index outside the known length
from typing import NamedTuple


class Pt(NamedTuple):
    x: int
    y: int


p = Pt(1, 2)
p[-1].bit_length()
p[2]  # ERROR index out of range
t: tuple[int, str] = (1, "a")
t[-2].bit_length()
t[1].upper()
t[0].upper()  # ERROR int has no upper
