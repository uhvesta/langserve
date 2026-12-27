# type(cls)(name, bases, namespace) returns type[_] when cls is type[Any]
from typing import Any


def clone_class(c: type[Any]) -> None:
    cls = type(c)(c.__name__, c.__bases__, {})
#   ^ type: type[_]
    _ = cls
