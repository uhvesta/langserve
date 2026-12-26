# variance inference: a frozen dataclass field is read-only and so covariant
from dataclasses import dataclass


@dataclass(frozen=True)
class F[T]:
    v: T


@dataclass
class M[T]:
    v: T


a = F[int](1)
b: M[float] = M[int](1)  # ERROR mutable field is invariant
