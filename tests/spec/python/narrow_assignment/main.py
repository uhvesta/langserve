# narrowing: assignment narrows a declared union until the next assignment
def f(flag: bool) -> None:
    v: int | str | None = None
    v.real  # ERROR None has no real
    v = 1
    v.bit_length()
    if flag:
        v = "s"
    v.upper()  # ERROR may be int
    v = "t"
    v.upper()
