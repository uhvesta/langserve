# String interpolation: wrong operand count or type.
def f():
    return "%x" % "f"  # ERROR dynamic type error
