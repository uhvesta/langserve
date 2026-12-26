# Assignments: tuples and strings have no element assignment.
def f():
    a = [1]
    a["0"] = 2  # ERROR dynamic type error
    return a
