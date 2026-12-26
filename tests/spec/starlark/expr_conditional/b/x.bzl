# Conditional expressions: an int reaches a string method.
def f(s):
    v = s if s else 0
    return v.upper()  # ERROR int has no upper
