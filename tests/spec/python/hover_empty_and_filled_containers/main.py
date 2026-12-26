# an empty list beside a filled one says nothing of its own
def f(some: list[int] | None, flag: bool) -> None:
    a = []
    if some:
        a = some
    print(a)
         #^ type: list[int]
    b = {} if flag else {"a": 1}
    print(b)
         #^ type: dict[str, int]
    print(tuple())
    c = tuple()
    print(c)
         #^ type: tuple[()]
