# Comparisons: ordering needs operands of one type, int and float aside.
def f():
    return None < None  # ERROR dynamic type error
