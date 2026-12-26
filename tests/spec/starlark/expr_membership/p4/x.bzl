# Membership tests: the right operand decides what may be on the left.
def f():
    return "a" in range(3)  # ERROR dynamic type error
