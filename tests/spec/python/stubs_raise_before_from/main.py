# raise/yield at end of line must not swallow 'from ... import ...' on the next line
def f(name: str) -> str:
    if name != "a":
        raise ValueError(name)
    from json import dumps
    x = dumps(1)
    print(x)
    #     ^ type: str
    return x

def g():
    yield
    from json import dumps
    y = dumps(1)
    print(y)
    #     ^ type: str
    yield y

def h(err: Exception) -> None:
    raise ValueError("bad") from err

def m(xs: list[int]):
    yield from xs
