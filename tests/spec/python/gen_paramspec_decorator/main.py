# generics ParamSpec: a decorator preserves the wrapped signature
from typing import Callable


def logged[**P, R](f: Callable[P, R]) -> Callable[P, R]:
    def inner(*args: P.args, **kwargs: P.kwargs) -> R:
        return f(*args, **kwargs)

    return inner


@logged
def area(w: int, h: int = 1) -> int:
    return w * h


area(2).bit_length()
area(2, h=3)
area("2")  # ERROR str for int
area(2, d=1)  # ERROR unknown keyword
area(2).upper()  # ERROR int has no upper
