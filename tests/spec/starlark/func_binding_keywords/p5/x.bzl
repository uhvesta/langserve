# Functions: keyword arguments that do not fit.
def g(a):
    return a

def f():
    return g(**[("a", 1)])  # ERROR bad call
