# String interpolation: wrong operand count or type.
def f():
    return "abc" % (1,)  # ERROR dynamic type error
