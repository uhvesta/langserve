# generics variance: list is invariant, Sequence covariant, parameters contravariant
from typing import Callable, Sequence


class Animal:
    pass


class Cat(Animal):
    pass


def herd(a: list[Animal]) -> None: ...


def view(a: Sequence[Animal]) -> None: ...


cats: list[Cat] = [Cat()]
view(cats)
herd(cats)  # ERROR list is invariant
herd([Cat()])


def on_animal(a: Animal) -> None: ...


def on_cat(c: Cat) -> None: ...


x: Callable[[Cat], None] = on_animal
y: Callable[[Animal], None] = on_cat  # ERROR parameter contravariance
