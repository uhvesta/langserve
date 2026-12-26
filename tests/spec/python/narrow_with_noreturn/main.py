# special types NoReturn: a call that never returns ends the flow
import sys
from typing import NoReturn


def die(msg: str) -> NoReturn:
    raise SystemExit(msg)


def bad_noreturn() -> NoReturn:  # ERROR function declared NoReturn can return
    print("returns")


def f(x: int | None) -> int:
    if x is None:
        die("none")
    return x


def g(x: int | None) -> int:
    if x is None:
        sys.exit(1)
    return x


def h(x: int) -> str:
    die("always")
