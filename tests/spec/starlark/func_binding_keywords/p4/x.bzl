# Functions: keyword arguments that do not fit.
def g(a, **kw):
    return a

def f():
    return g(**{"a": 1, 2: 3})  # ERROR bad call
