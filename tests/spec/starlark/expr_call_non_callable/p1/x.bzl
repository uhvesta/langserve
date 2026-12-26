# Function and method calls: the callee must be callable.
def f():
    return "f"()  # ERROR dynamic type error
