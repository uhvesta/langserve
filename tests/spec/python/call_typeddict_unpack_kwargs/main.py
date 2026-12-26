# callables Unpack for keyword arguments: TypedDict items become keyword parameters
from typing import NotRequired, TypedDict, Unpack


class Opts(TypedDict):
    name: str
    size: NotRequired[int]


def f(**kw: Unpack[Opts]) -> None:
    kw["name"].upper()
    kw["size"] if "size" in kw else 0
    kw["other"]  # ERROR no such key


f(name="a")
f(name="a", size=1)
f()  # ERROR missing name
f(name="a", colour=2)  # ERROR unexpected keyword
f(name=1)  # ERROR int for str
