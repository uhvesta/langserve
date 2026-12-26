# Dot expressions: a value lacks the attribute.
def f():
    return (1,).index(1)  # ERROR dynamic type error
