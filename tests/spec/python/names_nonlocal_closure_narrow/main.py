# a local mutated by a nested closure via nonlocal is not stuck at its initial None
from typing import Callable

def run(call: Callable[[Callable[[], None]], None]) -> None:
    err: Exception | None = None

    def inner() -> None:
        nonlocal err
        err = ValueError("boom")

    call(inner)
    if err is not None:
        c = err.__cause__
       #^ type: BaseException | None
        print(c)
