# Dot expressions: a value lacks the attribute.
def f():
    return {}.has_key("a")  # ERROR dynamic type error
