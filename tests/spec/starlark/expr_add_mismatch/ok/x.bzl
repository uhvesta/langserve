# Binary operators: the pairs + accepts.
def f():
    a = 1 + 2.5
#   ^ type: float
    b = "a" + "b"
#   ^ type: string
    c = [1] + ["x"]
#   ^ type: list
    d = (1,) + ()
#   ^ type: tuple
    e = 1 + 2
#   ^ type: int
    return a, b, c, d, e
