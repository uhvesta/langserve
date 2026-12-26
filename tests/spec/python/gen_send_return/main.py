# expressions 6.2.9 yield: send type, yield type and return value of a generator
from typing import Generator


def acc() -> Generator[int, str, bytes]:
    got = yield 0
    got.upper()
    yield 1
    return b""


def outer() -> Generator[int, str, None]:
    r = yield from acc()
    r.decode()
    r.upper  # bytes has upper


def use() -> None:
    g = acc()
    next(g).bit_length()
    g.send("x").bit_length()
    g.send(1)  # ERROR send takes str
    for v in acc():
        v.upper()  # ERROR int has no upper


def bad() -> Generator[int, None, None]:
    yield "a"  # ERROR str yielded where int expected
