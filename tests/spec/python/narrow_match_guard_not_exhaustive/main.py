# compound_stmts 8.6 guards: a guarded case does not remove the subject type
from typing import assert_never


def f(x: int | str) -> None:
    match x:
        case int() if x > 0:
            x.bit_length()
        case str():
            x.upper()
        case _:
            assert_never(x)  # ERROR int can still arrive


def g(x: int | str) -> str:
    match x:
        case int(n) if n > 0:
            return "pos"
        case int():
            return "int"
        case str(s):
            return s.upper()
