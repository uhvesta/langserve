# overload argument type expansion: bool expands to Literal True and False
from typing import Literal, overload


@overload
def read(binary: Literal[True]) -> bytes: ...
@overload
def read(binary: Literal[False]) -> str: ...
def read(binary: bool) -> bytes | str:
    return ""


def f(flag: bool) -> None:
    out: bytes | str = read(flag)
    read(True).decode()
    read(False).upper()
    read(flag).encode()  # ERROR may be bytes
