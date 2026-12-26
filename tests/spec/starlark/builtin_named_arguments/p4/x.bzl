# Built-in functions: most parameters are positional only.
def f():
    return sorted([], cmp = None)  # ERROR dynamic type error
