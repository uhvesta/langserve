# expressions 6.3.4 calls: positional-only names may be reused by **kwargs
def f(a: int, /, **kw: str) -> None: ...


f(1, a="x")
f(a=1)  # ERROR! a is positional only
f(1, b=2)  # ERROR kwargs values are str


def g(x: int, y: int = 0, /, z: int = 0) -> None: ...


g(1, 2, 3)
g(1, z=2)
g(1, y=2)  # ERROR! y is positional only
