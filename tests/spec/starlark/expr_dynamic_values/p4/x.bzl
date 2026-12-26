# Arithmetic operations: errors that depend on the value.
def f():
    return 1 << -1  # ERROR dynamic type error
