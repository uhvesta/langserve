# Assignments: nested targets, subscripts and loop targets.
def f():
    a, b = 1, "b"
#      ^ type: string
    (c, d) = [2.0, []]
#    ^ type: float
    [e, (g, h)] = (None, ({}, ()))
#        ^ type: dict
    m = {}
    for k, m[k] in [("x", 1)]:
        pass
    x, y = "a b".split(" ")
#      ^ type: string
    n = {"c": 0}
    n["c"] += 5
    i, j = {"p": 1, "q": 2}
#   ^ type: string
    a, b = b, a
    total = b + a.upper().count("B")
#   ^ type: int
    return c, d, e, g, h, m, x, y, n, i, j, total
