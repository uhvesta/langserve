# String interpolation: wrong operand count or type.
def f():
    return "%s %s" % "a"  # ERROR dynamic type error
