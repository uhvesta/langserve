# typeddict ReadOnly: items cannot be written or deleted, mutable contents still can
from typing import ReadOnly, TypedDict


class Band(TypedDict):
    name: str
    members: ReadOnly[list[str]]


def f(b: Band) -> None:
    b["name"] = "x"
    b["members"].append("y")
    b["members"] = []  # ERROR read only item
    del b["name"]  # ERROR required key cannot be deleted
