# Functions: too few and too many arguments.
g = lambda x, y = 0: x

def f():
    return g()  # ERROR bad call
