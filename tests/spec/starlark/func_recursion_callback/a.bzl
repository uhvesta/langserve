# Functions: a function handed to itself.
def apply(f):
    return f(len)  # ERROR recursion
