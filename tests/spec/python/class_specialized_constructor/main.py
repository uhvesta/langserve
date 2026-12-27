# constructors: explicit specialization constrains the __init__ arguments
class Box[T]:
    def __init__(self, item: T) -> None:
        self.item = item


Box[int](1).item.bit_length()
Box("s").item.upper()
Box[float](1).item.is_integer()
Box[int]("s")  # ERROR str is not int
Box()  # ERROR! missing argument
