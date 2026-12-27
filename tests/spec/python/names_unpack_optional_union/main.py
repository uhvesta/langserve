# unpacking an optional iterable union preserves the iterable arm's element type
from collections.abc import Mapping

def f(args: tuple[object, ...] | Mapping[str, object] | None) -> None:
    a, b = args  # type: ignore[misc]
    print(a, b)
         #^ type: object | str
