# protocol.rst / abc: a class with abstract methods left cannot be instantiated
from abc import ABC, abstractmethod


class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    @abstractmethod
    def name(self) -> str: ...


class Half(Shape):
    def area(self) -> float:
        return 1.0


class Full(Half):
    def name(self) -> str:
        return "full"


def use(s: Shape) -> str:
    return s.name()


use(Full())
Half()  # ERROR abstract method name not implemented
Shape()  # ERROR abstract class
