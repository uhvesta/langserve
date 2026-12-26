# qualifiers Final: not allowed in parameters or type arguments
from typing import Final


def f(x: Final[int]) -> None:  # ERROR Final in parameter
    pass


y: list[Final[int]] = []  # ERROR Final inside list
