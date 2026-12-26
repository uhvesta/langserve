# invalid overload definitions: a non-stub module needs an implementation
from typing import Protocol, overload


class P(Protocol):
    @overload
    def m(self, x: int) -> int: ...
    @overload
    def m(self, x: str) -> str: ...


@overload
def f(x: int) -> int: ...  # ERROR missing implementation
@overload
def f(x: str) -> str: ...
