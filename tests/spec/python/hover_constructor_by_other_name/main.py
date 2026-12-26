# a class with `__init__` called by another name, and one without
class A:
    def __init__(self, x: int) -> None: ...
class B: ...
class S:
    one = A
    two = B
    def f(self) -> None:
        a = self.one(1)
        print(a)
             #^ type: one
        b = self.two()
        print(b)
             #^ type: B
