# Binary operators: - * / // % on wrong operands.
def f():
    return [1] - [1]  # ERROR dynamic type error
