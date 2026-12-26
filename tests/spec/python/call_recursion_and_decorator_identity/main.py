# compound_stmts 8.7: decorators are applied to the function object
from typing import Callable


def keep[F: Callable[..., object]](f: F) -> F:
    return f


def stringify(f: Callable[[int], int]) -> Callable[[int], str]:
    return lambda n: str(f(n))


@keep
def fact(n: int) -> int:
    return 1 if n == 0 else n * fact(n - 1)


@stringify
@keep
def double(n: int) -> int:
    return n * 2


fact(3).bit_length()
double(3).upper()
double("a")  # ERROR str for int
