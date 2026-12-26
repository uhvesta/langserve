# datamodel 3.3.2 descriptors: a property with and without a setter
class Temp:
    def __init__(self) -> None:
        self._c = 0.0

    @property
    def celsius(self) -> float:
        return self._c

    @celsius.setter
    def celsius(self, v: float) -> None:
        self._c = v

    @property
    def kelvin(self) -> float:
        return self._c + 273.15


t = Temp()
t.celsius = 2
t.celsius += 0.5
t.celsius = "hot"  # ERROR str assigned to float property
t.kelvin.is_integer()
t.kelvin = 1.0  # ERROR property has no setter
Temp.celsius.fget
