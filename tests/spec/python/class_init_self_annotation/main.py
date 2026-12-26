# constructors __init__: an annotated self decides the specialization
from typing import overload


class Cell[T]:
    @overload
    def __init__(self: "Cell[str]") -> None: ...
    @overload
    def __init__(self, value: T) -> None: ...
    def __init__(self, value: object = "") -> None:
        self.value = value

    def get(self) -> T:
        raise NotImplementedError


Cell().get().upper()
Cell(3).get().bit_length()
Cell(3).get().upper()  # ERROR int has no upper
