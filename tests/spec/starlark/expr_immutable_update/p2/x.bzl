# Assignments: tuples and strings have no element assignment.
def f():
    r = range(3)
    r[0] = 1
    return r  # ERROR dynamic type error
