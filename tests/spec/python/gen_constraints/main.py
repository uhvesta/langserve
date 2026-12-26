# generics constrained type variables: the solution is exactly one of the constraints
from typing import TypeVar

AnyStr = TypeVar("AnyStr", str, bytes)


class Name(str):
    pass


def join(a: AnyStr, b: AnyStr) -> AnyStr:
    return a + b


join("a", "b").upper()
join(b"a", b"b").decode()
join(Name("a"), "b").upper()
join("a", b"b")  # ERROR mixed constraints
join(1, 2)  # ERROR int is not allowed
