# narrowing: a literal key discriminates a union of TypedDicts
from typing import Literal, TypedDict


class Ok(TypedDict):
    tag: Literal["ok"]
    value: int


class Err(TypedDict):
    tag: Literal["err"]
    message: str


def f(r: Ok | Err) -> str:
    if r["tag"] == "ok":
        return str(r["value"].bit_length())
    return r["message"]


def g(r: Ok | Err) -> None:
    r["value"]  # ERROR Err has no value
