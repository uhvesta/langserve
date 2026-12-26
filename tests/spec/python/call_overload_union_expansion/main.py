# overload step 3: a union argument is expanded and the returns are joined
from typing import overload


@overload
def conv(x: int) -> str: ...
@overload
def conv(x: str) -> int: ...
def conv(x: int | str) -> int | str:
    return x


def f(v: int | str, w: int | str | None) -> None:
    r = conv(v)
   #^ type: str | int
    print(r)
    conv(w)  # ERROR None matches no overload
