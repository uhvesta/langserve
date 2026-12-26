# generics: self types with a bound type variable behave like Self
from typing import Iterable


class Shape:
    def clone[S: Shape](self: S) -> S:
        return self


class Circle(Shape):
    r = 1


def all_of[T: Shape](items: Iterable[T]) -> list[T]:
    return [i.clone() for i in items]


Circle().clone().r.bit_length()
all_of([Circle()])[0].r.bit_length()
all_of([Shape()])[0].r  # ERROR Shape has no r
all_of([1])  # ERROR int is not a Shape
