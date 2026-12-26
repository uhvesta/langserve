# Built-in functions: arguments that are not collections.
def f():
    return dict([("a",)])  # ERROR dynamic type error
