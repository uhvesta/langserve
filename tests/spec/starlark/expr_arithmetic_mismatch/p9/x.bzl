# Binary operators: - * / // % on wrong operands.
def f():
    return -"a"  # ERROR dynamic type error
