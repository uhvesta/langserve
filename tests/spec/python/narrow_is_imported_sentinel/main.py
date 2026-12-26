from marks import sentinel, E

def f(a: float | E = sentinel, b: E | None | float = sentinel):
    a + 1  # ERROR
    if a is not sentinel:
        a + 1
    d = 0.5 if b is sentinel or b is None else b
    d + 1
    if a is sentinel:
        return
    a + 1
