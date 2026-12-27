# keyword arguments of functools.partial on an overloaded function lead to the parameter
from functools import partial
from typing import overload

@overload
def read_data(path: str, *, mode: str = "r") -> str: ...
@overload
def read_data(path: bytes, *, mode: str = "rb") -> bytes: ...
def read_data(path: str | bytes, *, mode: str = "r") -> str | bytes:
    return path

r = partial(read_data, mode="r")
                      #^ def: 6
