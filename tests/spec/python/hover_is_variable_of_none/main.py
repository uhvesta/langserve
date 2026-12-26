# `x is y` with a variable that is None does not narrow like `x is None`
def f(x: int | None, y: None) -> None:
    if x is y:
        a = x
        print(a)
             #^ type: int | None
    b = x
    print(b)
         #^ type: int | None
