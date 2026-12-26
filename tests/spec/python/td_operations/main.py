# typeddict supported operations: get, keys, update and unknown keys
from typing import NotRequired, TypedDict


class M(TypedDict):
    title: str
    year: NotRequired[int]


def f(m: M, k: str) -> None:
    m["title"].upper()
    m.get("year")
    y = m.get("year", 0)
    y.bit_length()
    if "year" in m:
        m["year"].bit_length()
    m["author"]  # ERROR unknown key
    m["title"] = 1  # ERROR int for str
    m.clear()  # ERROR not supported on TypedDict
    n: int = m.get("year")  # ERROR may be None
