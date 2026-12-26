# qualifiers @final: no subclassing and no overriding
from typing import final


class Base:
    @final
    def locked(self) -> None: ...

    def open(self) -> None: ...


@final
class Leaf(Base):
    def open(self) -> None: ...


class Sub(Leaf):  # ERROR base class is final
    pass


class Other(Base):
    def locked(self) -> None: ...  # ERROR overrides final method
