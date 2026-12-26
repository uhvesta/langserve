# datamodel 3.3.8 numeric types: the reflected method is tried when the left side fails
class Meters:
    def __add__(self, other: int) -> "Meters":
        return self

    def __radd__(self, other: str) -> str:
        return other

    def __rmul__(self, other: int) -> list[int]:
        return [other]


(Meters() + 1) + 2
("a" + Meters()).upper()
(3 * Meters()).append(1)
Meters() * 3  # ERROR no __mul__
1.5 + Meters()  # ERROR neither side supports it
