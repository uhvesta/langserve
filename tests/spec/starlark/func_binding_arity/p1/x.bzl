# Functions: too few and too many arguments.
def g(a, b):
    return a

def f():
    return g(1, 2, 3)  # ERROR bad call
