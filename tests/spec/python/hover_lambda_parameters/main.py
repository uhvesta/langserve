# the parameters of a lambda, where they are written
def f(xs: list[str]) -> None:
    a = sorted(xs, key=lambda one: len(one))
                                      #^ type: str
    print(a)
         #^ type: list[str]
