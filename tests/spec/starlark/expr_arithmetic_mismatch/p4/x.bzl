# Binary operators: - * / // % on wrong operands.
def f():
    return 1.5 * "a"  # ERROR dynamic type error
