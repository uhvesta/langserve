# generics defaults for type parameters
class Box[T = int]:
    def __init__(self, item: T | None = None) -> None:
        self.item = item

    def get(self) -> T:
        raise NotImplementedError


Box().get().bit_length()
Box("s").get().upper()
Box[str]().get().upper()
x: Box = Box[int]()
x.get().upper()  # ERROR bare Box means Box of int
