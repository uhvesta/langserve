# overload call evaluation: arity filtering then first matching signature
from typing import overload


@overload
def get(key: str) -> str: ...
@overload
def get(key: str, default: int) -> str | int: ...
@overload
def get(key: int) -> bytes: ...
def get(key: str | int, default: int | None = None) -> str | int | bytes:
    return ""


get("a").upper()
get(1).decode()
get("a", 1).upper()  # ERROR int has no upper
get(1.5)  # ERROR no matching overload
get("a", "b")  # ERROR no matching overload
get()  # ERROR no overload takes zero arguments
