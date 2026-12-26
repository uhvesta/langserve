# expressions 6.7 binary arithmetic: numeric result types
def f(a: int, b: float) -> None:
    (a / a).is_integer()
    (a // a).bit_length()
    (a + b).is_integer()
    (a % a).bit_length()
    divmod(a, a)[0].bit_length()
    (a / a).bit_length()  # ERROR true division gives float
    "a" * a
    [1] * b  # ERROR list times float
    b << 1  # ERROR float does not shift
