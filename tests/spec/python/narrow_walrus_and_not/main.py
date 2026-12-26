# narrowing: assignment expressions narrow the bound name
def find(k: str) -> int | None:
    return 1 if k else None


def f() -> int:
    if (n := find("a")) is not None:
        return n
    return n  # ERROR None returned as int


def g() -> None:
    while (v := find("b")) is not None:
        v.bit_length()
    v.bit_length()  # ERROR None has no bit_length
