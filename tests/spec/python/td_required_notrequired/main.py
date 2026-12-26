# typeddict: total=False with Required, and NotRequired in a total dict
from typing import NotRequired, Required, TypedDict


class A(TypedDict, total=False):
    id: Required[int]
    nick: str


class B(TypedDict):
    id: int
    nick: NotRequired[str]


a: A = {"id": 1}
b: B = {"id": 1, "nick": "n"}
a2: A = {"nick": "n"}  # ERROR missing id
b2: B = {"nick": "n"}  # ERROR missing id
b3: B = {"id": 1, "extra": 2}  # ERROR unknown key
A(id=1, nick="x")
B(nick="x")  # ERROR missing id
