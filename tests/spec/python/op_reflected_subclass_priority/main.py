# datamodel 3.3.8: a right operand of a subclass that overrides the reflected method goes first
class Base:
    def __add__(self, other: "Base") -> int:
        return 1


class Derived(Base):
    def __radd__(self, other: Base) -> str:
        return ""


(Base() + Base()).bit_length()
r = Base() + Base()
r.upper()  # ERROR int has no upper
