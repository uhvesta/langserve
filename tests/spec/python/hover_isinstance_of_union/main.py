# a class that nothing in the union rules out is a last resort; `float` as written takes int too
from collections.abc import Iterable, AsyncIterable
def f(a: Iterable[bytes] | AsyncIterable[bytes] | str, b: float | str | None, c: str) -> None:
    if isinstance(a, AsyncIterable):
        d = a
        print(d)
             #^ type: AsyncIterable[bytes]
    if not isinstance(b, str):
        e = b
        print(e)
             #^ type: int | float | None
    if isinstance(c, bytes):
        g = c
        print(g)
             #^ type: <subclass of str and bytes>
