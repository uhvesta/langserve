# Comparisons: ordering needs operands of one type, int and float aside.
def f():
    s = set([1])
    return s < s + s  # ERROR dynamic type error
