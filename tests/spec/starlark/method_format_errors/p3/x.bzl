# string.format: fields that do not match the arguments.
def f():
    return "{} {0}".format(1)  # ERROR dynamic type error
