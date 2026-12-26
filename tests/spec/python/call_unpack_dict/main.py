# expressions 6.3.4: **mapping unpacking checks the value type
def f(a: int, b: int = 0) -> None: ...


def g(d: dict[str, int], s: dict[str, str]) -> None:
    f(**d)
    f(**s)  # ERROR str values for int parameters
    f(1, **d)
