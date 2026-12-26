# a TypeVar that only the result has is settled by who calls the result
from typing import Any, Callable, TypeVar
F = TypeVar("F", bound=Callable[..., Any])
def option(name: str) -> Callable[[F], F]: ...
def run(a: int) -> str: ...
def f() -> None:
    a = option("x")(run)
    print(a(1))
    b = option("x")(run)(1)
    print(b)
         #^ type: str
