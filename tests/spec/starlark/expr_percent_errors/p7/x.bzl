# String interpolation: wrong operand count or type.
def f():
    return "%(x)s" % {}  # ERROR dynamic type error
