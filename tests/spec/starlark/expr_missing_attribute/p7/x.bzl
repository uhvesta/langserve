# Dot expressions: a value lacks the attribute.
def f():
    return getattr("a", "nope")  # ERROR dynamic type error
