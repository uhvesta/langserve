# Hashing: a tuple is hashable only if its elements are.
def f():
    d = {}
    d[(1, [2])] = 1  # ERROR unhashable element
