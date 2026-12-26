# literal legal and illegal parameterizations
from enum import Enum
from typing import Literal


class C(Enum):
    A = 1


ok1: Literal[-5, 0x1F, True, None, "s", b"b", C.A]
ok2: Literal[Literal[1, 2], 3] = 2
bad1: Literal[3.14]  # ERROR float literal
x = 1
bad2: Literal[x]  # ERROR variable in Literal
y: Literal[1, 2] = 3  # ERROR not in literal
