# show: tuple[T, ...] keeps ellipsis for plain TypeVar; TypeVar/ParamSpec/TypeVarTuple forms display cleanly
from typing import ParamSpec, TypeVar, TypeVarTuple

T = TypeVar("T")
P = ParamSpec("P")
Ts = TypeVarTuple("Ts")


def f(a: tuple[T, ...], b: tuple[*Ts]) -> None:
    v1 = a
#   ^ type: variable v1: tuple[T, ...]
    v2 = b
#   ^ type: variable v2: tuple[*Ts]
    p = P
#   ^ type: variable p: P
    t = T
#   ^ type: variable t: type[T]
    ts = Ts
#   ^ type: variable ts: type[Ts]
