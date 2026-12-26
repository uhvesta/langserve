# Function and method calls: the callee must be callable.
def f():
    d = {"f": 1}
    return d["f"](2)  # ERROR dynamic type error
