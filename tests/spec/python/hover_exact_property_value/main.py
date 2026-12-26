# a property that takes what it gives holds what was put in; a test that fails says nothing about the code after
class R:
    def __init__(self) -> None:
        self._m: int | None = None
    @property
    def m(self) -> int | None:
        return self._m
    @m.setter
    def m(self, v: int | None) -> None:
        self._m = v
def f(r: R) -> None:
    r.m = 90
    a = r.m
    print(a)
         #^ type: Literal[90]
    if r._m is None:
        r._m = 3
    b = r._m
    print(b)
         #^ type: int
