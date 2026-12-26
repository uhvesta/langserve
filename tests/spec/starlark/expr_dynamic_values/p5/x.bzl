# Arithmetic operations: errors that depend on the value.
def f():
    d = {"a": 1}
    return d["b"]  # ERROR dynamic type error
