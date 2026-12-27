# iteration: for m in enum where enum: type[E] (E bound to Enum) yields E
from enum import Enum
from typing import TypeVar

E = TypeVar("E", bound=Enum)


def f(enum: type[E]) -> None:
    for m in enum:
        a = m
#       ^ type: variable a: E
