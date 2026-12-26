# Built-in functions: most parameters are positional only.
def f():
    return {}.get()  # ERROR dynamic type error
