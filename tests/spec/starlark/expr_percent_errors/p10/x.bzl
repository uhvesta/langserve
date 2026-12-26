# String interpolation: wrong operand count or type.
def f():
    return "%i" % 1  # ERROR dynamic type error
