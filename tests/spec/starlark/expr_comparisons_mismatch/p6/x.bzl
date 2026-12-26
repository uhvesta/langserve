# Comparisons: ordering needs operands of one type, int and float aside.
def f():
    return sorted([1, "a"])  # ERROR dynamic type error
