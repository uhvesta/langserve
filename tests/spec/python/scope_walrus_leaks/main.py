# expressions 6.12 assignment expressions: inside a comprehension they bind in the containing scope
def f(values: list[int]) -> int:
    seen = [last := v for v in values]
    print(seen)
    return last


def g(line: str) -> str:
    if (n := len(line)) > 3:
        return line[:n]
    n.bit_length()
    return n  # ERROR int returned as str
