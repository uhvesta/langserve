# expressions 6.14 lambdas: parameter types come from the expected callable type
from typing import Callable


def apply(f: Callable[[int], str], v: int) -> str:
    return f(v)


apply(lambda n: str(n + 1), 1).upper()
apply(lambda n: n.upper(), 1)  # ERROR int has no upper
apply(lambda a, b: "", 1)  # ERROR wrong arity
g = lambda x, y=2: x
g(1)
g(1, 2, 3)  # ERROR too many arguments
