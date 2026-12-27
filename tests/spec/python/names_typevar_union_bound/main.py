# a TypeVar bounded by a union resolves members present on every arm
from typing import Generic, TypeVar

class A:
    def enter(self) -> int:
        return 1

class B:
    def enter(self) -> str:
        return ""

T = TypeVar("T", bound="A | B")

class Box(Generic[T]):
    def __init__(self, item: T) -> None:
        self._item = item

    def run(self) -> None:
        v = self._item.enter()
                      #^ def: 5
        print(v)
             #^ type: int | str
