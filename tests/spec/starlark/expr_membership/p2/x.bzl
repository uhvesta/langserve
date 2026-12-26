# Membership tests: the right operand decides what may be on the left.
def f():
    return "a" in 5  # ERROR dynamic type error
