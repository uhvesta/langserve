# a comment gives a type to what is assigned
class C:
    def __init__(self, r: int | None) -> None:
        self.c = r  # type: int | None
        self.d = []  # type: list[int]
def f(c: C) -> None:
    a = c.c
    print(a)
         #^ type: int | None
    b = c.d
    print(b)
         #^ type: list[int]
    e = {}  # type: dict[str, int]
    g = e
    print(g)
         #^ type: dict[str, int]
    h = 1  # type: ignore
    print(h)
