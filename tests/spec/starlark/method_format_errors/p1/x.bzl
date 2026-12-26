# string.format: fields that do not match the arguments.
def f():
    return "{2}".format(1, 2)  # ERROR dynamic type error
