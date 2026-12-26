# qualifiers Final: a final declared without value must be set in __init__
from typing import Final


class Point:
    x: Final[int]
    y: Final[int]  # ERROR never initialized

    def __init__(self) -> None:
        self.x = 1


Point().x.bit_length()
