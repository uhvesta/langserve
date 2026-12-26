# protocol: type[] and class objects against protocols
from typing import Protocol


class Factory(Protocol):
    def __call__(self) -> "Product": ...


class Product:
    pass


class NeedsArg(Product):
    def __init__(self, n: int) -> None: ...


def build(f: Factory) -> Product:
    return f()


build(Product)
build(NeedsArg)  # ERROR constructor needs n
