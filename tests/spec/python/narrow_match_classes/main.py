# compound_stmts 8.6 class patterns: capture by __match_args__ and narrowing
from dataclasses import dataclass
from typing import assert_never


@dataclass
class Lit:
    value: int


@dataclass
class Neg:
    inner: "Expr"


@dataclass
class Add:
    left: "Expr"
    right: "Expr"


Expr = Lit | Neg | Add


def ev(e: Expr) -> int:
    match e:
        case Lit(v):
            return v
        case Neg(inner=Lit(value=v)):
            return -v
        case Neg(inner):
            return -ev(inner)
        case Add(a, b):
            return ev(a) + ev(b)
        case _:
            assert_never(e)


def missing(e: Expr) -> None:
    match e:
        case Lit() | Neg():
            pass
        case _:
            assert_never(e)  # ERROR Add not handled
