# callables: **TypedDict unpacking checks NotRequired field types and required parameters
from typing import NotRequired, TypedDict


class Opts(TypedDict):
    a: int
    b: NotRequired[int]


class GoodOpts(TypedDict):
    a: int
    b: NotRequired[str]


def f(*, a: int, b: str = "") -> None: ...


def req(*, a: int, b: str) -> None: ...


def g(bad: Opts, good: GoodOpts) -> None:
    f(**good)
    f(**bad)  # ERROR not assignable
    req(**good)  # ERROR missing
