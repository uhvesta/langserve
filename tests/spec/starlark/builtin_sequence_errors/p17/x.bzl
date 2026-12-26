# Built-in functions: arguments that are not collections.
def f():
    return enumerate([], "1")  # ERROR dynamic type error
