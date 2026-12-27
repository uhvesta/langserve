# PEP 750: Template and Interpolation attribute types, iteration, and concatenation
from string.templatelib import Interpolation

def f(x: int, it: Interpolation[int]) -> None:
    t = t"val={x!r:>5}" + t"!"
    s = t.strings
    print(s)
    #     ^ type: tuple[str, ...]
    its = t.interpolations
    print(its)
    #     ^ type: tuple[Interpolation[Any], ...]
    vs = t.values
    print(vs)
    #     ^ type: tuple[Any, ...]
    for part in t:
        print(part)
        #     ^ type: str | Interpolation[Any]
    v = it.value
    print(v)
    #     ^ type: int
    c = it.conversion
    print(c)
    #     ^ type: Literal['a', 'r', 's'] | None
