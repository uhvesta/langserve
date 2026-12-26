# Comparisons: ordering needs operands of one type, int and float aside.
def f():
    return {} < {}  # ERROR dynamic type error
