# compound_stmts 8.7: parameters after * or *args are keyword only
def f(a: int, *, b: str = "", c: int) -> None: ...


f(1, c=2)
f(1, c=2, b="x")
f(1, "x", c=2)  # ERROR! too many positional arguments
f(1)  # ERROR! missing keyword argument c


def g(*items: int, sep: str) -> str:
    return sep


g(sep="")
g(1, 2, sep=",").upper()
g(1, 2, ",")  # ERROR! str is not int and sep missing
