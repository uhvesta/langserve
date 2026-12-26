# Dot expressions: a value lacks the attribute.
def f():
    return [1].count(1)  # ERROR dynamic type error
