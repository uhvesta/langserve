# class dunders on type[_T] with a constrained or union-bound TypeVar resolve via type
from typing import Callable, TypeVar

_T = TypeVar("_T", int, str)

def info(cls: type[_T]) -> str:
    n = cls.__name__
    print(n)
         #^ type: str
    b = cls.__bases__
    print(b)
         #^ type: tuple[type[Unknown], ...]
    return n
