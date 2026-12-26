# or and and: result types and short circuit.
def f(x, y):
    a = x or "none"
#   ^ type: string
    b = x and x[0]
#   ^ type: list
    c = y or 0
#   ^ type: int
    d = y and y.upper()
#   ^ type: NoneType
    e = not x
#   ^ type: bool
    g = 1 or fail("never")
#   ^ type: int
    h = (y or []) + [1]
#   ^ type: list
    i = len(x) > 0 and x[0] == 1
#   ^ type: bool
    return a, b, c, d, e, g, h, i
