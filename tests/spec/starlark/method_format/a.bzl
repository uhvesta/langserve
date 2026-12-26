# string.format: every accepted field form.
def f():
    a = "{} {}".format(1, "b")
    b = "{1} {0} {0}".format("x", "y")
    c = "{k} {}".format(1, k = 2)
    d = "{{}} {0} {x}".format("q", x = [])
    e = "{}".format((1, 2), "unused")
    g = "{a}{b}".format(**{"a": 1, "b": 2})
#   ^ type: string
    return a, b, c, d, e, g
