# bool | Literal[True] from `or` collapses to bool
from enum import Enum

class Mode(Enum):
    A = 1
    B = 2

def is_ab(m: Mode) -> bool:
    r = m is Mode.A or m is Mode.B
    print(r)
         #^ type: bool
    return r
