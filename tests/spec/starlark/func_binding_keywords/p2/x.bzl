# Functions: keyword arguments that do not fit.
def g(**kw):
    return kw

def f():
    return g(x = 1, **{"x": 2})  # ERROR bad call
