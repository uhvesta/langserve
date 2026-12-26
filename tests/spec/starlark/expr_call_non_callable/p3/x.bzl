# Function and method calls: the callee must be callable.
def f():
    return None()  # ERROR dynamic type error
