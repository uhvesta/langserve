# Slice expressions: a slice keeps the type of the sliced value; indices are clamped.
def f():
    s = "banana"
    a = s[1]
#   ^ type: string
    b = s[-100:100:2]
#   ^ type: string
    l = [1, "two", (3,)]
    c = l[1]
#   ^ type: string
    d = l[-1]
#   ^ type: tuple
    e = l[5:]
#   ^ type: list
    g = (1, 2, 3)[::-1]
#   ^ type: tuple
    h = range(10)[2]
#   ^ type: int
    i = range(10)[2:4]
#   ^ type: range
    j = s[None:None:None]
    return a, b, c, d, e, g, h, i, j
