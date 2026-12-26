# string.format: fields that do not match the arguments.
def f():
    return "{a[0]}".format(a = [1])  # ERROR dynamic type error
