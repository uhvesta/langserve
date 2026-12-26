# datamodel 3.3.2.2 invoking descriptors: __get__ on class and instance access
from typing import Self, overload


class Field:
    @overload
    def __get__(self, obj: None, owner: type) -> Self: ...
    @overload
    def __get__(self, obj: object, owner: type) -> int: ...
    def __get__(self, obj: object | None, owner: type) -> "Self | int":
        return self if obj is None else 1

    def __set__(self, obj: object, value: int) -> None: ...

    def describe(self) -> str:
        return "field"


class Model:
    size = Field()


Model.size.describe().upper()
Model().size.bit_length()
Model().size = 3
Model().size = "3"  # ERROR setter takes int
Model().size.describe()  # ERROR int has no describe
