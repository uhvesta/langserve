# string.format: fields that do not match the arguments.
def f():
    return "{name}".format(other = 1)  # ERROR dynamic type error
