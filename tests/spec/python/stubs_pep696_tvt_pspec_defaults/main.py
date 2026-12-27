# PEP 695/696: TypeVarTuple and ParamSpec defaults, Concatenate, and nested unpacking
from typing import Callable, Concatenate, ParamSpec

class Tup[*Ts = *tuple[int, str]]:
    def get(self) -> tuple[*Ts]: ...

class Fn[**P = [int, str]]:
    f: Callable[P, None]

class FnEll[**P = ...]:
    f: Callable[P, int]

class Inner[T, *Ts]:
    def get(self) -> tuple[T, *Ts]: ...

class Outer[T, *Us]:
    x: Inner[T, *Us]

P = ParamSpec("P")
def add_prefix(f: Callable[Concatenate[int, P], str]) -> Callable[Concatenate[bool, str, P], int]: ...

def check(
    t: Tup,
    tb: Tup[bool],
    fn: Fn,
    fe: FnEll,
    o: Outer[bool, int, str],
    h: Callable[[int, float, bytes], str],
) -> None:
    a = t.get()
    print(a)
    #     ^ type: tuple[int, str]
    b = tb.get()
    print(b)
    #     ^ type: tuple[bool]
    c = fn.f
    print(c)
    #     ^ type: (int, str) -> None
    d = fe.f
    print(d)
    #     ^ type: (...) -> int
    e = o.x.get()
    print(e)
    #     ^ type: tuple[bool, int, str]
    g = add_prefix(h)
    print(g)
    #     ^ type: (bool, str, float, bytes) -> int
