# Function and method calls: the callee must be callable.
def f():
    a = [len]
    return a(1)  # ERROR dynamic type error
