# protocol: protocols cannot be instantiated, explicit subclasses inherit defaults
from typing import Protocol


class Greets(Protocol):
    name: str

    def greet(self) -> str:
        return "hi " + self.name

    def must(self) -> int: ...


class Impl(Greets):
    def __init__(self) -> None:
        self.name = "i"

    def must(self) -> int:
        return 1


Impl().greet().upper()
Greets()  # ERROR! cannot instantiate protocol
