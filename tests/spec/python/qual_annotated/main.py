# qualifiers Annotated: behaves as the base type; it needs metadata
from typing import Annotated

Age = Annotated[int, "years"]


def f(a: Age) -> str:
    return str(a.bit_length())


f(3)
f("3")  # ERROR str for int
x: Annotated[Annotated[list[str], 1], 2] = ["a"]
x[0].upper()
Age()  # ERROR Annotated alias is not callable
bad: Annotated[int]  # ERROR Annotated needs metadata
