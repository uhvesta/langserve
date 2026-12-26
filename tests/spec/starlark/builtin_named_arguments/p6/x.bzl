# Built-in functions: most parameters are positional only.
def f():
    return "a".split(sep = "a", limit = 1)  # ERROR dynamic type error
