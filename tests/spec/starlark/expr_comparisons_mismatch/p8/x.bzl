# Comparisons: ordering needs operands of one type, int and float aside.
def f():
    return min([{}, {}])  # ERROR dynamic type error
