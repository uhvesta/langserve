from typing import Callable, ParamSpec, TypedDict, Unpack

P = ParamSpec("P")


class Options(TypedDict):
    name: str


def f(**kw: Unpack[Options]) -> None:
    print(kw.get("name"))


def later(g: Callable[P, int], *args: P.args, **kw: P.kwargs) -> None:
    print(g, args, kw)


def two(a: int, b: int) -> int:
    return a + b


f()
f(colour=1)
later(two, 1)
