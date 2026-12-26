# Comparisons: ordering needs operands of one type, int and float aside.
def f():
    return [1, "a"] < [1, 2]  # ERROR dynamic type error
