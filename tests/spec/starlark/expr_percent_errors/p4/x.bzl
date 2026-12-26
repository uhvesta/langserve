# String interpolation: wrong operand count or type.
def f():
    return "%d" % True  # ERROR dynamic type error
