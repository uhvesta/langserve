# Subscript expressions: index types and values that take none.
def f():
    return [1][True:]  # ERROR dynamic type error
