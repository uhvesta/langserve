from typing import IO, Any
def f(mode: str = "rb") -> IO[Any]:
    if mode not in {"r", "rb"}:
        raise ValueError
    if mode == "rb":
        return open("a", mode)
    return open("a", mode, encoding="x")
