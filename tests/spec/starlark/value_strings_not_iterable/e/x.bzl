# Strings: elems is the explicit way, ints are not iterable either.
N = 3

def f():
    return [c for c in N]  # ERROR bad call
