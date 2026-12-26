# an attribute set on one way only is what it was, or that
class S:
    x: object = None
class R:
    v: int | None = None
def f(r: R, flag: bool) -> None:
    if flag:
        r.v = 1
    a = r.v
    print(a)
         #^ type: int | None
