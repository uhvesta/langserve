# typeddict inheritance: a mutable item cannot change type
from typing import TypedDict


class X(TypedDict):
    x: str


class Y(X):
    x: int  # ERROR cannot override mutable item
