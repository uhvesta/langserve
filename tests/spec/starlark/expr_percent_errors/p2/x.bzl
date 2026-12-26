# String interpolation: wrong operand count or type.
def f():
    return "%s %s" % ["a", "b"]  # ERROR dynamic type error
