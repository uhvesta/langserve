# generics variance: a covariant variable cannot be a parameter type
from typing import Generic, TypeVar

T_co = TypeVar("T_co", covariant=True)


class Box(Generic[T_co]):
    def __init__(self, item: T_co) -> None:
        self._item = item

    def get(self) -> T_co:
        return self._item

    def put(self, item: T_co) -> None:  # ERROR covariant type in parameter
        pass
