# overload on methods with self and keyword selection
from typing import overload


class Store:
    @overload
    def load(self, *, raw: int) -> int: ...
    @overload
    def load(self, *, name: str) -> str: ...
    def load(self, *, raw: int = 0, name: str = "") -> int | str:
        return raw or name


s = Store()
s.load(raw=1).bit_length()
s.load(name="n").upper()
s.load()  # ERROR no matching overload
s.load(raw=1, name="n")  # ERROR no matching overload
Store.load(s, name="n").upper()
