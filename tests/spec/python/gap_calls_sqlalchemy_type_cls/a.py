# gap: sqlalchemy/util/deprecations.py:333-337 keeps type[_T] on `if type(cls) is type:` (pyright narrows to type)
# gap: pandas/core/common.py:335-337 slice.{start,stop,step} descriptors return Any instead of bound TypeVars
from typing import TypeVar

_T = TypeVar("_T")


def decorate(cls: type[_T]) -> type[_T]:
    if type(cls) is type:
        _name = cls.__name__
        _bases = cls.__bases__
    return cls


def check_slice(obj: object) -> bool:
    return isinstance(obj, slice) and obj.start is None and obj.stop is None and obj.step is None
