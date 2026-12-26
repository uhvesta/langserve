# special cases for float and complex: int is accepted where float is expected
def f(x: float, c: complex) -> None: ...


f(1, 1.0)
f(True, 2)
f("1", 0)  # ERROR str is not float
f(1j, 0)  # ERROR complex is not float


def g(x: float) -> None:
    if isinstance(x, int):
        x.bit_length()
    x.bit_length()  # ERROR float part has no bit_length
