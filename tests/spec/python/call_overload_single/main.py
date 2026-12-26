# overload definitions: at least two overloads are required
from typing import overload


@overload
def f(x: int) -> int: ...  # ERROR single overload
def f(x: int) -> int:
    return x
