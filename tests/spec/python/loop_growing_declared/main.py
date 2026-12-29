from typing import Tuple


def part(at: int) -> Tuple[int, str]:
    return at, "a"


def key(at: int) -> Tuple[str, ...]:
    at, one = part(at)
    k: Tuple[str, ...] = (one,)
    while at < 10:
        k.nothing  # ERROR no such member
        at, one = part(at)
        k += (one,)
    k.nothing  # ERROR no such member
    return k
