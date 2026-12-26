# protocol runtime_checkable: only decorated protocols work with isinstance
from typing import Protocol, runtime_checkable


@runtime_checkable
class Sized2(Protocol):
    def __len__(self) -> int: ...


class Plain(Protocol):
    def run(self) -> None: ...


def f(x: object) -> None:
    if isinstance(x, Sized2):
        len(x)
    if isinstance(x, Plain):  # ERROR not runtime checkable
        pass
