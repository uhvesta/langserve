# callables default argument values: the default must match the annotation
def ok(a: int | None = None, b: float = 1, c: list[str] = []) -> None: ...


def bad(a: int = None) -> None: ...  # ERROR None default for int


def late(n: int, items: tuple[int, ...] = ()) -> int:
    return n + len(items)


late(1).bit_length()
