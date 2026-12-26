# Subscript expressions: index types and values that take none.
def f():
    return {}[1:2]  # ERROR dynamic type error
