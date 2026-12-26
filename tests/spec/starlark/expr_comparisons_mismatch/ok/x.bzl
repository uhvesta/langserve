# Comparisons: equality works across types, ordering across int and float.
def f():
    a = 1 == "1"
#   ^ type: bool
    b = 1 < 1.5
#   ^ type: bool
    c = [1, 2] < [1, 3]
    d = ("a", 1) <= ("a", 2)
    e = False < True
    g = None != 0
    h = {} == []
    return a, b, c, d, e, g, h
