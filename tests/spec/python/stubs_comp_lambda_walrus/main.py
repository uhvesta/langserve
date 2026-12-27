# comprehension iterable: walrus inside nested lambda belongs to lambda scope
def f() -> list[int]:
    return [x for x in (lambda: [y := 1])()]
