# Assignments: tuples and strings have no element assignment.
def f():
    s = "a"
    s[0] = "b"  # ERROR dynamic type error
    return s
