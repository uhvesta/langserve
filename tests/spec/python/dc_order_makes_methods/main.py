from abc import ABC, abstractmethod
from dataclasses import dataclass

class Ordered(ABC):
    @abstractmethod
    def __lt__(self, o: object) -> bool: ...
@dataclass(order=True)
class A(Ordered):
    x: int
@dataclass
class B(Ordered):
    x: int
A(1)
B(1)  # ERROR!
