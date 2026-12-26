# Subscript expressions: index types and values that take none.
def f():
    s = "ab"
    return s["a":]  # ERROR dynamic type error
