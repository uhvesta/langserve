# int and float: arguments that cannot be converted.
def f():
    return int(float("nan"))  # ERROR dynamic type error
