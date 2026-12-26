# Function and method calls: the callee must be callable.
def f():
    x = 1
    return x()  # ERROR dynamic type error
