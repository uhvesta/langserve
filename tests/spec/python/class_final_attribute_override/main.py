# qualifiers Final: class finals cannot be overridden or reassigned
from typing import Final


class Base:
    LIMIT: Final = 10
    other = 1

    def __init__(self) -> None:
        self.ident: Final[int] = 1

    def bump(self) -> None:
        self.ident = 2  # ERROR cannot assign final attribute


class Child(Base):
    LIMIT = 11  # ERROR override of final
    other = 2


Base.LIMIT = 3  # ERROR cannot assign final
