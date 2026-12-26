# datamodel 3.3.2.4 __slots__: assignment to an attribute not in the slots
class Point:
    __slots__ = ("x", "y")

    def __init__(self) -> None:
        self.x = 1
        self.y = 2
        self.z = 3  # ERROR z is not in __slots__


class Loose(Point):
    def __init__(self) -> None:
        super().__init__()
        self.w = 4


Loose().w.bit_length()
