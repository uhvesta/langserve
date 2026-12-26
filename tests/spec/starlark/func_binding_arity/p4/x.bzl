# Functions: too few and too many arguments.
def g(a, *, b = 1):
    return a

def f():
    return g(1, 2)  # ERROR bad call
