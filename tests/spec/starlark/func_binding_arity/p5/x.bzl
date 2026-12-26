# Functions: too few and too many arguments.
def g():
    return 1

def f():
    return g(*[1])  # ERROR bad call
