# narrowing: the declared and narrowed types at each point
def f(x: int | str | None) -> None:
    if x is None:
        return
    print(x)
         #^ type: int | str
    if isinstance(x, str):
        print(x)
             #^ type: str
    else:
        print(x)
             #^ type: int
    print(x)
         #^ type: int | str
