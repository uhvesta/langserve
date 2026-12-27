found = None
taken = None


def look() -> None:
    global found
    found = [1, 2]


def f() -> int:
    seen = None

    def g() -> None:
        nonlocal seen
        seen = (1, 2)

    g()
    look()
    return seen[0] + found[0]
