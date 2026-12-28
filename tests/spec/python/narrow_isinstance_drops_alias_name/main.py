from typing import Callable, Mapping

Pos = int
Heads = Mapping[str, str]


class Mark: ...


def f(a: Pos | Mark, b: Pos | None, c: Heads | Callable[[], int]):
    if isinstance(a, int):
        print(a)
        #     ^ type: int
    if not isinstance(a, Mark):
        print(a)
        #     ^ type: int
    if b is not None:
        print(b)
        #     ^ type: Pos
    print(a)
    #     ^ type: int | Mark
    if isinstance(c, Mapping):
        print(c)
        #     ^ type: Mapping[str, str]


def whole(pos: Pos):
    if not isinstance(pos, int):
        return
    print(pos)
    #     ^ type: int
