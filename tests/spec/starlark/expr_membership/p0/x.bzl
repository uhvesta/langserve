# Membership tests: the right operand decides what may be on the left.
def f():
    return 1 in "abc"  # ERROR dynamic type error
