# narrowing: early return and raise narrow the rest of the block
def f(s: str | None) -> str:
    if s is None:
        return ""
    return s.upper()


def g(s: str | None) -> str:
    if not s:
        pass
    return s.upper()  # ERROR None has no upper


def h(s: str | None) -> str:
    if s is None:
        raise ValueError
    return s


def i(s: str | None) -> str:
    assert s is not None
    return s


def j(s: str | None) -> None:
    s is not None and s.upper()
    s is None or s.upper()
    s and s.upper()
    s.upper() if s else ""
    s.upper() if s is None else ""  # ERROR None has no upper
