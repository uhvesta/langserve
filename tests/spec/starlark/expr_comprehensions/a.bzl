# Comprehensions: element types follow the body.
def f():
    a = [(x, y) for x in range(5) if x % 2 == 0 for y in range(x) if y]
    p = a[0]
#   ^ type: tuple
    b = {x: [x] * x for x in (1, 2)}
    q = b[2]
#   ^ type: list
    c = [[c.upper() for c in w.elems()] for w in ["ab"]]
    r = c[0][0]
#   ^ type: string
    d = [k for k in {"z": 1}]
    s = d[0]
#   ^ type: string
    e = [x * y + z for (x, y), z in [((2, 3), 5), (("o", 2), "!")]]
    t = e[1]
#   ^ type: string
    g = {w: i for i, w in enumerate("a b".split(" "))}
    u = g["b"]
#   ^ type: int
    return a, b, c, d, e, g
