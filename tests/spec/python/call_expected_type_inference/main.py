# generics: the declared target type guides inference of a literal argument
def wrap[T](x: T) -> list[T]:
    return [x]


a: list[float] = wrap(1)
b: list[int | str] = wrap("s")
c: list[str] = wrap(1)  # ERROR int where str expected
d: list[object] = [1, "a"]
e: dict[str, list[int]] = {"a": []}
e["a"].append("x")  # ERROR str into list of int
