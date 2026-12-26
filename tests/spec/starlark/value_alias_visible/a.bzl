# Identity and mutation: before freezing everything is shared.
def _grow(y):
    y.append(1)

def f():
    x = []
    y = x
    _grow(y)
    first = x[0]
#   ^ type: int
    t = (x, 2)
    t[0].append("two")
    second = x[1]
#   ^ type: string
    return first, second
