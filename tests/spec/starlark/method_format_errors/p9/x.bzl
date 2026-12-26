# string.format: fields that do not match the arguments.
def f():
    return "{!r}".format("a")  # ERROR dynamic type error
