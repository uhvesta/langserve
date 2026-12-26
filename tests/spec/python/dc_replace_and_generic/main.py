# dataclasses generic: type arguments are solved from the fields
from dataclasses import dataclass


@dataclass
class Box[T]:
    value: T
    other: T | None = None


Box(1).value.bit_length()
Box("s").value.upper()
Box[int](1, 2)
Box[int]("s")  # ERROR str for int
Box(1).value.upper()  # ERROR int has no upper
