# narrowing: a literal field discriminates a union of classes
from typing import Literal


class Circle:
    kind: Literal["circle"] = "circle"
    r: float = 1.0


class Square:
    kind: Literal["square"] = "square"
    side: float = 2.0


def area(s: Circle | Square) -> float:
    if s.kind == "circle":
        return s.r * s.r
    return s.side * s.side


def bad(s: Circle | Square) -> float:
    if s.kind == "square":
        return s.r  # ERROR Square has no r
    return s.r
