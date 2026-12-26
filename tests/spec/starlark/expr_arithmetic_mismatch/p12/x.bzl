# Binary operators: - * / // % on wrong operands.
def f():
    return 1 & 1.0  # ERROR dynamic type error
