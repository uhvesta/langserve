# typeddict class-based syntax: methods are not allowed
from typing import TypedDict


class Bad(TypedDict):
    a: int

    def m(self) -> None:  # ERROR method in TypedDict
        pass
