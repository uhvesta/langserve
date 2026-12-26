# Dot expressions: a value lacks the attribute.
def f():
    return getattr("a", 1)  # ERROR dynamic type error
