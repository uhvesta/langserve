# A TypeVar as a value is an object of the class TypeVar.
from typing import TypeVar

T = TypeVar("T")


def note(f) -> None:
    A = TypeVar("A")
    f.__annotations__.update({"val": A, "return": A})
#                                    ^ type: A: TypeVar
    name = T.__name__
    print(name)
#         ^ type: name: str
    print(T.nothing)  # ERROR a TypeVar has no such member


def same(x: T) -> T:
    y: T = x
    return y
#          ^ type: y: T


def kind(x: type[T]) -> T:
    print(x)
#         ^ type: x: type[T]
    return x()


print(same(1))
