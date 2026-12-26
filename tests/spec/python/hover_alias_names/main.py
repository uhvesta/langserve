# what is declared by an alias is shown by its name
from typing import TypeAlias, Callable, Awaitable, Union
Pos: TypeAlias = int
Text = str | bytes
Call = Union[Callable[[int], None], Callable[[int], Awaitable[None]]]
def f(p: Pos, t: Text | None, c: list[Call]) -> None:
    p += 1
    print(p)
         #^ type: Pos
    print(t)
         #^ type: Text | None
    if t:
        print(t)
             #^ type: Text
    for one in reversed(c):
        print(one)
             #^ type: Call
