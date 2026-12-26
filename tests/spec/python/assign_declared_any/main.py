from typing import Any

class A: ...
def take(m: dict[str, int]): ...
def f():
    a: Any = A()
    take({"f": a})
    d = {"f": a}
    take(d)
    take({"f": A()})  # ERROR
