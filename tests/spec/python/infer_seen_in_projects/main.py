# types that released projects rely on: rebound parameters, `self` of a named tuple, names made by `global`
from __future__ import annotations

import dataclasses
from typing import IO, Any, Callable, Iterable, Literal, NamedTuple, Optional, Sequence, Tuple, Type, Union


class Style: ...


def rebound(value: Iterable[Any], args: Optional[Sequence[Any]]) -> None:
    value = list(value)
    print(value)
#         ^ type: list[Any]
    args = [value, *(args if args is not None else ())]
    print(args)
#         ^ type: list[Any]


class Span(NamedTuple):
    start: int
    end: int
    style: Union[str, Style]

    def move(self) -> None:
        start, end, style = self
        print(start, style)
#             ^ type: int
        print(style)
#             ^ type: str | Style


class M:
    def add(self, s: str | None = None) -> list[str]:
        return []

    def str(self) -> str:
        return str(self)


def main() -> None:
    global _logger
    _logger = 1


def uses() -> None:
    print(_logger)
#         ^ type: int


SEQ: "Literal['\\n', '\\r\\n']" = "\r\n"


def pick(n: Optional[int], a: Union[Tuple[int, int], Type[ValueError]]) -> object:
    value = {None: a, 1: a}[n]
    if value is ValueError:
        raise value
#             ^ type: type[ValueError]
    return value


@dataclasses.dataclass(eq=False)
class Base:
    trace: int


@dataclasses.dataclass(eq=False)
class Chain(Base):
    chain: "list[int]"

    def __init__(self, chain: "list[int]") -> None:
        super().__init__(trace=chain[0])
        super().__init__(chain=chain)  # ERROR no such field in the base


class Printer:
    _dispatch: dict[Callable[..., str], Callable[[Printer, Any, IO[str]], None]] = {}

    def _d(self, object: Any, stream: IO[str]) -> None: ...

    _dispatch[dict.__repr__] = _d


async def rows(xs):
    gen = ([i async for i in xs] for j in [1, 2])
    return [x async for x in gen]
