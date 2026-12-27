# narrowing: type[Any] must not be eliminated by isinstance against a non-metaclass
from typing import Any


class ParamType:
    pass


def f(guessed: type[Any] | tuple[type[Any], ...] | ParamType | None) -> int:
    if isinstance(guessed, tuple):
        return 1
    if isinstance(guessed, ParamType):
        return 2
    a = guessed
#   ^ type: variable a: type[Any] | None
    if guessed is str or guessed is None:
        return 3
    if guessed is int:
        return 4
    b = guessed
#   ^ type: variable b: type[Any]
    return 5
