# Dot expressions: a value lacks the attribute.
def f():
    n = 1
    return n.bit_length()  # ERROR dynamic type error
