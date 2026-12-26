from enum import IntEnum
from typing import Literal, NamedTuple

class T(IntEnum):
    A = 1
    B = 2
class M(NamedTuple):
    data: str
    type: Literal[T.A] = T.A
class N(NamedTuple):
    data: None = None
    type: Literal[T.B] = T.B
def f(m: M | N):
    m.data.upper()  # ERROR
    assert m.type == T.A
    m.data.upper()
