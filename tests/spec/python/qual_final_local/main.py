# qualifiers Final: locals cannot be rebound by any construct
from typing import Final


def f() -> None:
    a: Final = 1
    b: Final = []
    b.append(1)
    a = 2  # ERROR cannot assign final
    b += [2]  # ERROR cannot augment final


MAX: Final = 10
for MAX in range(3):  # ERROR loop target is final
    pass
