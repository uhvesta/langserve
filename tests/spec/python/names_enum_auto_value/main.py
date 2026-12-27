# enum auto() values resolve to int when read inside the enum body
from enum import IntFlag, auto

class Ops(IntFlag):
    EQ = auto()
    ORD = auto()
    CMP = EQ | ORD
         #^ type: int
