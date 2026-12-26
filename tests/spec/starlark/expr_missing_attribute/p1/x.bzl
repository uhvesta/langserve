# Dot expressions: a value lacks the attribute.
def f():
    return [].add(1)  # ERROR dynamic type error
