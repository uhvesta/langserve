# Comparisons: ordering needs operands of one type, int and float aside.
def f():
    return max(1, "a")  # ERROR dynamic type error
