# protocol members: a mutable attribute member is invariant, a property member covariant
from typing import Protocol


class HasValue(Protocol):
    value: float


class ReadsValue(Protocol):
    @property
    def value(self) -> float: ...


class IntHolder:
    value: int = 0


class Ro:
    @property
    def value(self) -> float:
        return 1.0


def mutate(h: HasValue) -> None: ...


def read(h: ReadsValue) -> None: ...


read(IntHolder())
read(Ro())
mutate(IntHolder())  # ERROR int attribute is not a mutable float
mutate(Ro())  # ERROR read-only property
