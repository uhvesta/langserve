# special types type[]: class objects and their constructors
class U:
    def __init__(self, n: int = 0) -> None:
        self.n = n


class P(U):
    pass


def make[T: U](cls: type[T]) -> T:
    return cls(1)


def f(c: type[U]) -> None:
    c().n.bit_length()
    c("x")  # ERROR str for int


make(P).n.bit_length()
make(int)  # ERROR int is not a U
t: type[P] = U  # ERROR base class for subclass type
u: type[U] = P
