# compound_stmts 8.6 literal, or and as patterns bind the narrowed value
from typing import Literal


def f(x: Literal[1, 2, 3]) -> None:
    match x:
        case 1 | 2 as low:
            ok: Literal[1, 2] = low
        case other:
            three: Literal[3] = other


def g(x: int | str | None) -> str:
    match x:
        case None:
            return ""
        case str() as s:
            return s
        case n:
            return n  # ERROR int returned as str
