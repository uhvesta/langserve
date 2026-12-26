# Name resolution: isinstance is not a builtin.
def f(x):
    return isinstance(x, str)  # ERROR undefined
