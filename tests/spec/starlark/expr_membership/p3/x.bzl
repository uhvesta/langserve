# Membership tests: the right operand decides what may be on the left.
def f():
    return None not in "abc"  # ERROR dynamic type error
