# compound_stmts 8.1-8.3: bindings on every path make the name definitely bound
def f(flag: bool) -> str:
    if flag:
        v = "a"
    else:
        v = "b"
    return v


def g(flag: bool) -> int:
    while True:
        if flag:
            r = 1
            break
    return r


def h(xs: list[int]) -> int:
    try:
        first = xs[0]
    except IndexError:
        raise
    return first


def i(flag: bool) -> int:
    if flag:
        n = 1
    elif not flag:
        return 0
    else:
        return 1
    return n
