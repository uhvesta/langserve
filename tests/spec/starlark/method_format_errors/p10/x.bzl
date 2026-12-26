# string.format: fields that do not match the arguments.
def f():
    return "{x!s}".format(x = 1)  # ERROR dynamic type error
