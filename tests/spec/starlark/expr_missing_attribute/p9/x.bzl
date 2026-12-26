# Dot expressions: a value lacks the attribute.
def f():
    s = "s"
    return s.is_digit()  # ERROR dynamic type error
