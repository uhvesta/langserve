# narrowing: a narrowed name that is reassigned later is not narrowed inside a lambda
from typing import Callable


def f(x: str | None) -> Callable[[], str]:
    if x is None:
        x = "d"
    return lambda: x.upper()


def g(x: str | None) -> None:
    if x is not None:
        def inner() -> str:
            return x.upper()

        inner()
