# String interpolation: wrong operand count or type.
def f():
    return "%s" % ("a", "b")  # ERROR dynamic type error
