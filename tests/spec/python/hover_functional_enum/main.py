# an enum made by a call, and a sentinel made from it
import enum
from typing import Final
Kind = enum.Enum("Kind", "none some")
Side = enum.Enum("Side", ["left", "right"])
none: Final = Kind.none
def f(x: int | Kind) -> None:
    a = Kind.some.value
    print(a)
         #^ type: Literal[2]
    b = Side.left
    print(b)
         #^ type: Literal[Side.left]
    if x is Kind.none:
        c = x
        print(c)
             #^ type: Literal[Kind.none]
