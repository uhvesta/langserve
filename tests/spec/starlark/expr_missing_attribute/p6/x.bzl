# Dot expressions: a value lacks the attribute.
def f():
    return "a".format_map({})  # ERROR dynamic type error
