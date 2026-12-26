# simple_stmts 7.2 assignment: chained and starred targets get element types
def f(t: tuple[int, str, bytes], xs: list[str]) -> None:
    a = b = 1
    a.bit_length()
    b.bit_length()
    x, *y = t
    x.bit_length()
    y.append(b"")
    *p, q = t
    q.decode()
    m, *n = xs
    m.upper()
    n.append("z")
    (c, d), e = (1, "a"), 2
    d.upper()
    e.upper()  # ERROR int has no upper
    g, h = 1  # ERROR int is not iterable
    i, j = (1, 2, 3)  # ERROR too many values
