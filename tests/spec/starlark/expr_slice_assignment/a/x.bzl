# Slice expressions: a slice cannot be assigned.
def f():
    a = [1, 2, 3]
    a[0:1] = [9]  # ERROR slice assignment
    return a
