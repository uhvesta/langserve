# constructors __new__: when __new__ returns another type __init__ is not considered
class Odd:
    def __new__(cls) -> int:
        return 0

    def __init__(self, x: str) -> None: ...


Odd().bit_length()
Odd().upper()  # ERROR! int has no upper
