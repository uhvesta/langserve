from itertools import chain
from typing import Generic, Literal, TypeVar

D = TypeVar("D", bound=bool, covariant=True, default=Literal[True])
class W(Generic[D]): ...
def f(c: type[W] = W, d: type[chain[int]] = chain): ...
f(W, chain)
f(int)  # ERROR
