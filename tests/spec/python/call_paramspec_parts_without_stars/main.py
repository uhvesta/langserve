"""`P.args` on parameters without stars is a mistake that Python never looks at."""
from typing import Callable, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


def run(f: Callable[P, R], args: P.args, kwargs: P.kwargs) -> R:
    return f(*args, **kwargs)


def plain(f, args, kwargs):
    return f(*args, **kwargs)


print(run(max, (1, 2), {}), plain(max, (1, 2), {}))


def later():
    plain(max, (1, 2))  # ERROR!
