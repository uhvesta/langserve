# generics scoping rules for type variables: an inner generic class cannot reuse the outer variable
from typing import Generic, TypeVar

T = TypeVar("T")


class Outer(Generic[T]):
    def method(self, x: T) -> T:
        return x

    class Inner(Generic[T]):  # ERROR T already used by outer class
        pass
