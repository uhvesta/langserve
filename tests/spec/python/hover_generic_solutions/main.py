# generics: solved type arguments of calls and constructors
class Box[T]:
    def __init__(self, v: T) -> None:
        self.v = v


def first[T](xs: list[T]) -> T:
    return xs[0]


def f(a: list[str]) -> None:
    b = Box(1)
    print(b)
         #^ type: Box[int]
    c = Box(a)
    print(c)
         #^ type: Box[list[str]]
    d = first(a)
    print(d)
         #^ type: str
    e = c.v
    print(e)
         #^ type: list[str]
