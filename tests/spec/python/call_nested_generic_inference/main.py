# generics: inference flows through nested calls
def first[T](xs: list[T]) -> T:
    return xs[0]


def wrap[T](x: T) -> list[T]:
    return [x]


def pair[A, B](a: A, b: B) -> tuple[A, B]:
    return a, b


first(wrap(wrap(1))).append(2)
first(first(wrap(wrap("a")))).upper()
pair(first(wrap(1)), wrap("s"))[1][0].upper()
pair(1, "s")[0].upper()  # ERROR int has no upper
