# Built-in methods: list and dict method results.
def f():
    l = [3, "s"]
    m = {"a": 1}
    a = [1, 2].index(2)
#   ^ type: int
    b = l.pop()
#   ^ type: string
    c = l.pop(0)
#   ^ type: int
    d = l.append(1)
#   ^ type: NoneType
    e = l.extend((2,))
#   ^ type: NoneType
    g = l.insert(-100, 0)
#   ^ type: NoneType
    h = m.get("a")
#   ^ type: int
    i = m.get("zz")
#   ^ type: NoneType
    j = m.get("zz", "d")
#   ^ type: string
    k = m.keys()
#   ^ type: list
    n = m.values()
#   ^ type: list
    o = m.items()
#   ^ type: list
    p = m.setdefault("new", [])
#   ^ type: list
    q = m.pop("a")
#   ^ type: int
    r = m.pop("a", None)
#   ^ type: NoneType
    s = m.popitem()
#   ^ type: tuple
    t = m.update([("z", 1)], y = 2)
#   ^ type: NoneType
    u = m.clear()
#   ^ type: NoneType
    return [a, b, c, d, e, g, h, i, j, k, n, o, p, q, r, s, t, u]
