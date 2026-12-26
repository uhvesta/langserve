# overload step 6: the first matching overload wins
from typing import overload


class A:
    pass


class B(A):
    pass


@overload
def f(x: B) -> int: ...
@overload
def f(x: A) -> str: ...
def f(x: A) -> int | str:
    return 0


f(B()).bit_length()
f(A()).upper()
f(B()).upper()  # ERROR int has no upper
