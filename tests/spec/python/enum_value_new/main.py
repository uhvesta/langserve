# `value` of an enum whose `__new__` sets `_value_`.
from enum import Enum, IntEnum


class Code(IntEnum):
    def __new__(cls, value: int, phrase: str = "") -> "Code":
        obj = int.__new__(cls, value)
        obj._value_ = value
        return obj

    def text(self) -> str:
        v = self.value
        return str(v)
#                  ^ type: v: int

    OK = 200, "fine"
    BAD = 400


class Loose(Enum):
    # What `__new__` makes of it is not declared anywhere.
    def __new__(cls, a, b):
        obj = object.__new__(cls)
        obj._value_ = a
        return obj

    ONE = 1, "x"


def show() -> None:
    v = Code.OK.value
    print(v + 1)
#         ^ type: v: int
    w = Loose.ONE.value
    w.anything()


Code.OK.name = "x"  # ERROR it is a property without setter
