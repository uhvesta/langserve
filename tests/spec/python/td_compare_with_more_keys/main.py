from typing import TypedDict

class Opt(TypedDict, total=False):
    x: int
def f(o: Opt):
    assert o == {"x": 1, "test": True}
    p: Opt = {"x": 1, "test": True}  # ERROR
