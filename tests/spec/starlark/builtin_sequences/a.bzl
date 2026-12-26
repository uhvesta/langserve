# Built-in functions: collections built from collections.
def f():
    a = list((1, 2))
#   ^ type: list
    b = tuple([1])
#   ^ type: tuple
    c = dict([("a", 1), ["b", 2]], c = 3)
#   ^ type: dict
    d = sorted({"b": 1, "a": 2})
#   ^ type: list
    e = reversed((1, 2))
#   ^ type: list
    g = enumerate(["x"], 1)
#   ^ type: list
    h = zip([1], ["a"])
#   ^ type: list
    i = zip()
#   ^ type: list
    j = range(3)
#   ^ type: range
    k = len(range(0, 10, 3))
#   ^ type: int
    l = any([0, ""])
#   ^ type: bool
    m = all([])
#   ^ type: bool
    n = set([1, 1])
#   ^ type: set
    o = max([3, 1])
#   ^ type: int
    p = max("two", "three", key = len)
#   ^ type: string
    q = min(1, 2.5)
#   ^ type: int
    r = enumerate(["x"])[0]
#   ^ type: tuple
    s = zip([1], ["a"])[0][1]
#   ^ type: string
    t = sorted(["b", "a"], reverse = True)[0]
#   ^ type: string
    u = dict(c)["c"]
#   ^ type: int
    return [a, b, c, d, e, g, h, i, j, k, l, m, n, o, p, q, r, s, t, u]
