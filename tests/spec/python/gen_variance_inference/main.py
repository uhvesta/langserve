# variance inference for PEP 695 classes: read-only use is covariant, mutation is invariant
class Reader[T]:
    def __init__(self, v: T) -> None:
        self._v = v

    def get(self) -> T:
        return self._v


class Cell[T]:
    def __init__(self, v: T) -> None:
        self.v = v

    def set(self, v: T) -> None:
        self.v = v


class Writer[T]:
    def write(self, v: T) -> None: ...


a: Reader[float] = Reader[int](1)
b: Cell[float] = Cell[int](1)  # ERROR invariant
c: Writer[int] = Writer[float]()
d: Writer[float] = Writer[int]()  # ERROR contravariant
e: Reader[int] = Reader[float](1.0)  # ERROR covariant only
