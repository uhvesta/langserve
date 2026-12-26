# Arithmetic operations: errors that depend on the value.
def f():
    a = (1,)
    return a[-2]  # ERROR dynamic type error
