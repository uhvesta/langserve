# enums: members cannot be reassigned
from enum import IntEnum, StrEnum


class Level(IntEnum):
    LOW = 1
    HIGH = 2


class Tag(StrEnum):
    A = "a"


(Level.LOW + 1).bit_length()
Level.HIGH > Level.LOW
Tag.A.upper()
"x" + Tag.A
Level.LOW = 5  # ERROR cannot assign to enum member
Level.LOW.upper()  # ERROR int enum has no upper
