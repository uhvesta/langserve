# typeddict functional syntax and generic TypedDicts
from typing import TypedDict

Point = TypedDict("Point", {"x": int, "class": str})


class Box[T](TypedDict):
    item: T


p: Point = {"x": 1, "class": "c"}
p["class"].upper()
p["y"]  # ERROR unknown key

b: Box[int] = {"item": 1}
b["item"].bit_length()
c: Box[int] = {"item": "s"}  # ERROR str for int


def unbox[T](box: Box[T]) -> T:
    return box["item"]


unbox(Box[str](item="a")).upper()
isinstance(p, Point)  # ERROR TypedDict not usable in isinstance
