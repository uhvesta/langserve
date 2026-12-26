# protocol: structural assignability without inheritance
from typing import Protocol


class Closer(Protocol):
    def close(self) -> None: ...


class File:
    def close(self) -> None: ...


class Wrong:
    def close(self, force: bool) -> None: ...


class Defaulted:
    def close(self, force: bool = False) -> None: ...


def shut(c: Closer) -> None:
    c.close()
    c.open()  # ERROR not a protocol member


shut(File())
shut(Defaulted())
shut(Wrong())  # ERROR incompatible signature
shut(object())  # ERROR no close
