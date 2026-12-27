# ParamSpec kwargs.get resolves to dict.get
from typing import Callable, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

def wrap(fn: Callable[P, R]) -> Callable[P, R]:
    def inner(*args: P.args, **kwargs: P.kwargs) -> R:
        v = kwargs.get("flag")
       #^ type: object | None
        print(v)
        return fn(*args, **kwargs)
    return inner
