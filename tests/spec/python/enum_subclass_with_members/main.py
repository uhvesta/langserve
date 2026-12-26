# enums: an enum with members is implicitly final
from enum import Enum


class Base(Enum):
    def describe(self) -> str:
        return "x"


class Shape(Base):
    SQUARE = 1


class More(Shape):  # ERROR cannot subclass enum with members
    TRIANGLE = 3


Shape.SQUARE.describe().upper()
