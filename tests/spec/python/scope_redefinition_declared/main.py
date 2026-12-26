# annotations: a declared type applies to every later assignment of the name
def f() -> None:
    n: int = 1
    n = "s"  # ERROR str assigned to int
    n.bit_length()


def g() -> None:
    m: int | str = 1
        m = "s"
       #^ type: str
    m.upper()
    m = 1.5  # ERROR float assigned to int or str
