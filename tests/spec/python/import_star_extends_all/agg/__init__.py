# aggregates __all__
from . import parts
from .parts import *

__all__ = ["two"]
__all__ += parts.__all__


def two() -> None: ...


def three() -> None: ...
