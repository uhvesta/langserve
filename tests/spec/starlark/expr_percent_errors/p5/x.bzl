# String interpolation: wrong operand count or type.
def f():
    return "%z" % 1  # ERROR dynamic type error
