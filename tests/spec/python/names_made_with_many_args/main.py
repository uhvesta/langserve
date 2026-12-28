# Mirrors attrs/src/attr/_make.py `ClassProps`:
# Unannotated `__init__` with >12 arguments must still record argument types via `made_with`.


class Props:
    def __init__(
        self,
        a1,
        a2,
        a3,
        a4,
        a5,
        a6,
        a7,
        a8,
        a9,
        a10,
        a11,
        a12,
        a13,
        a14,
        a15,
        a16,
    ):
        self.a1 = a1
        self.a2 = a2
        self.a3 = a3
        self.a4 = a4
        self.a5 = a5
        self.a6 = a6
        self.a7 = a7
        self.a8 = a8
        self.a9 = a9
        self.a10 = a10
        self.a11 = a11
        self.a12 = a12
        self.a13 = a13
        self.a14 = a14
        self.a15 = a15
        self.a16 = a16


def check() -> None:
    p = Props(
        True, True, True, True, True, True, True, True,
        True, True, True, True, True, True, 42, "hi",
    )
    x = p.a15
#   ^ type: int
    y = p.a16
#   ^ type: str
    _ = (x, y)
