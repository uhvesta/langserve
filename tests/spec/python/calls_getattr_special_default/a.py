# calls: getattr with typing.Union default picks _T overload, not bool
import types
from typing import Union


def f() -> None:
    u = getattr(types, "UnionType", Union)
#   ^ type: variable u: type[Union]
