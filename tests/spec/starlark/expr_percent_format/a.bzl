# String interpolation: the operand may be a lone value or a tuple.
def f():
    a = "%s and %r" % ("x", "y")
#   ^ type: string
    b = "%d %i" % (1, 2.9)
    c = "%s" % [1, 2]
    d = "%s" % ((1, 2),)
    e = "100%%" % ()
    g = "%(k)s" % {"k": 1}
    h = "%x %o %X" % (255, 8, 255)
    i = "%s" % {"a": 1}
    return a, b, c, d, e, g, h, i
