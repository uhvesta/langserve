# Membership tests: the right operand decides what may be on the left.
def f():
    return 1 in None  # ERROR dynamic type error
