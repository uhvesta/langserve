# Assignments: tuples and strings have no element assignment.
def f():
    s = set()
    s[0] = 1
    return s  # ERROR dynamic type error
