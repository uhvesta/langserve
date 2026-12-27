# type parameters in Generic[...] and Protocol[...] bases resolve to their TypeVar with type[T]
from typing import Generic, Protocol, TypeVar

T = TypeVar("T")

class Visitor(Generic[T]):
                     #^ type: type[T]
                     #^ def: 4
    pass

class Reader(Protocol[T]):
                     #^ type: type[T]
                     #^ def: 4
    def read(self) -> T: ...
