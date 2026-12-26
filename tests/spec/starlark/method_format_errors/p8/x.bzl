# string.format: fields that do not match the arguments.
def f():
    return "{:>3}".format(1)  # ERROR dynamic type error
