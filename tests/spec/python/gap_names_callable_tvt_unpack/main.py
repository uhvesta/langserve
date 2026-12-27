# gap (trio): Callable[[*PosArgsT], Awaitable[RetT]] renders as (**PosArgsT) in show.blood:118
from collections.abc import Awaitable, Callable
from typing import TypeVar, TypeVarTuple

PosArgsT = TypeVarTuple("PosArgsT")
RetT = TypeVar("RetT")

def run(fn: Callable[[*PosArgsT], Awaitable[RetT]], *args: *PosArgsT) -> Callable[[*PosArgsT], Awaitable[RetT]]:
    f = fn
#   ^ type: variable f: (*PosArgsT) -> Awaitable[RetT]
    print(f)
    return f
