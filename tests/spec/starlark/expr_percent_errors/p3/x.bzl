# String interpolation: wrong operand count or type.
def f():
    return "%d" % "1"  # ERROR dynamic type error
