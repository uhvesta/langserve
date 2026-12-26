# parts of any length inside a tuple
def f(xs: list[str]) -> None:
    a = (None, *xs)
    print(a)
         #^ type: tuple[None, *tuple[str, ...]]
    b = list(map(tuple, [range(1)]))
    print(b)
         #^ type: list[tuple[int, ...]]
