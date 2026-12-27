# expressions 6.3.4: unpacking a tuple of known length fills that many slots
def f(a: int, b: str) -> None: ...


pair: tuple[int, str] = (1, "a")
f(*pair)
triple = (1, "a", 2)
f(*triple)  # ERROR! too many arguments
f(*(1, 2))  # ERROR int for str


def g(xs: list[int]) -> None:
    def h(a: int, b: int, c: int = 0) -> None: ...

    h(*xs)
