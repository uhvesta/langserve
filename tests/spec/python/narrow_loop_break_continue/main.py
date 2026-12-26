# narrowing: declared types are re-narrowed inside loops with break and continue
def f(items: list[str | None]) -> str:
    found: str | None = None
    for it in items:
        if it is None:
            continue
        it.upper()
        found = it
        break
    found.upper()  # ERROR may be None
    if found is None:
        found = "d"
    return found


def g(n: int) -> int:
    cur: int | None = n
    while cur is not None:
        cur.bit_length()
        cur = cur - 1 if cur > 0 else None
    return cur  # ERROR None returned as int
