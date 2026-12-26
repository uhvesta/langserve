# Hashing: a tuple holding a list.
def g():
    d = {}
    d[(1, [2])] = 1

def f():
    return g()  # ERROR bad call
