# Assignments: tuples and strings have no element assignment.
def f():
    t = (1,)
    t[0] = 2
    return t  # ERROR dynamic type error
