# Binary operators: - * / // % on wrong operands.
def f():
    return [1] | [2]  # ERROR dynamic type error
