# narrowing: callable(x) else branch excludes a TypeVar bound to Callable
from collections.abc import Callable, Iterable
from typing import Any, TypeVar

_ProcT = TypeVar("_ProcT", bound=Callable[..., Any])


def normalize(processors: _ProcT | Iterable[_ProcT] | None) -> list[_ProcT]:
    if processors is None:
        return []
    if callable(processors):
        a = processors
#       ^ type: variable a: _ProcT
        return [a]
    b = processors
#   ^ type: variable b: Iterable[_ProcT]
    return list(b)
