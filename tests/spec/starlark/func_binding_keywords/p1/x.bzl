# Functions: keyword arguments that do not fit.
def g(a):
    return a

def f():
    return g(1, a = 2)  # ERROR bad call
