# gap: parity.py:700 strips @fn from P@fn.args / P@fn.kwargs (hits click, starlette, pandas, scrapy-utils)
from collections.abc import Callable
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


def wrap(fn: Callable[P, R]) -> Callable[P, R]:
    def inner(*args: P.args, **kwargs: P.kwargs) -> R:
#              ^ type: parameter args: P.args
        return fn(*args, **kwargs)
    return inner
