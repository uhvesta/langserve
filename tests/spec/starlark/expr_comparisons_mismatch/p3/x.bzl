# Comparisons: ordering needs operands of one type, int and float aside.
def f():
    return [1] < (1,)  # ERROR dynamic type error
