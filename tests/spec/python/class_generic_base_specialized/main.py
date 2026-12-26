# generics arbitrary generic types as base classes
from typing import Generic, TypeVar

K = TypeVar("K")
V = TypeVar("V")


class Pair(Generic[K, V]):
    def __init__(self, k: K, v: V) -> None:
        self.k = k
        self.v = v

    def swap(self) -> "Pair[V, K]":
        return Pair(self.v, self.k)


class Named(Pair[str, V]):
    def title(self) -> str:
        return self.k.upper()


n = Named("a", 1)
n.swap().k.bit_length()
n.swap().v.upper()
Named(1, 2)  # ERROR first argument must be str
