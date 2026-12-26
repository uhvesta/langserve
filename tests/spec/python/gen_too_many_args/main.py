# generics specialization rules: the number of type arguments must match
class One[T]:
    pass


a: One[int]
b: One[int, str]  # ERROR too many type arguments
c: int[str]  # ERROR int is not generic
d: dict[str]  # ERROR dict takes two
