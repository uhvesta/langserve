# `sum` gives `T | Literal[0]`: with `T` an int that is int, also in what a function without annotation gives.
def size(b):
    return sum(len(x) for x in b)


def pad(b):
    return len(b) * 4


def show() -> None:
    f = size
    print(f)
#         ^ type: f: (b) -> int
    table = {"q": size, "b": pad}
    print(table)
#         ^ type: table: dict[str, (b) -> int]
    part = sum([1.5])
    print(part)
#         ^ type: part: float | Literal[0]
