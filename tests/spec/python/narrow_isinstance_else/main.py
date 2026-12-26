# narrowing: isinstance narrows both branches
class A:
    a = 1


class B:
    b = ""


def f(x: A | B) -> None:
    if isinstance(x, A):
        x.a.bit_length()
    else:
        x.b.upper()
    x.a  # ERROR B has no a


def g(x: object) -> int:
    if not isinstance(x, (int, str)):
        return 0
    if isinstance(x, str):
        return len(x)
    return x.bit_length()
