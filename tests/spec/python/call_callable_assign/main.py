# callables assignability: parameter kinds and defaults
from typing import Callable


def pos(a: int, b: str) -> None: ...


def with_default(a: int, b: str = "", c: int = 0) -> None: ...


def kwonly(a: int, *, b: str) -> None: ...


def var(*args: object, **kwargs: object) -> None: ...


f: Callable[[int, str], None] = pos
f = with_default
f = var
f = kwonly  # ERROR b cannot be passed positionally
g: Callable[[int], None] = pos  # ERROR requires two arguments
h: Callable[..., None] = kwonly
h(anything=1)
i: Callable[[int], int] = var  # ERROR returns None
