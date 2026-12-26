# aliases: generic type aliases substitute their parameters
from typing import TypeAlias, TypeVar

T = TypeVar("T")
Pairs: TypeAlias = list[tuple[str, T]]
type Table[V] = dict[str, list[V]]
Num = int | float

p: Pairs[int] = [("a", 1)]
q: Pairs[int] = [("a", "b")]  # ERROR str for int
t: Table[str] = {"a": ["b"]}
u: Table[str] = {"a": [1]}  # ERROR int for str
n: Num = 1
n2: Num = "x"  # ERROR str is not Num


def f(v: Num) -> None:
    if isinstance(v, int):
        v.bit_length()
    else:
        v.is_integer()
