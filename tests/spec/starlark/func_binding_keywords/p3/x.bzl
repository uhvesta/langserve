# Functions: keyword arguments that do not fit.
def g(a, *args):
    return a

def f():
    return g(1, args = 2)  # ERROR bad call
