from abc import ABC, abstractmethod
from numbers import Number

print(Number())  # ERROR~ only in the stubs


class Shape(ABC):
    def __init__(self):
        self.a = 1

    @abstractmethod
    def area(self): ...


def later():
    Shape()  # ERROR!
