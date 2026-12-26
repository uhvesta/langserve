# expressions 6.11 boolean operations: the result is one of the operands
def f(a: int | None, b: str) -> None:
    r = a or b
    r.real  # ERROR str has no real
    s = b and 1
    t = a if a is not None else 0
    t.bit_length()
    u = a or 0
    u.bit_length()
    v = not a
    v.real
