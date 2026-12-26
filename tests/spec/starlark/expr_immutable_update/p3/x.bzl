# Assignments: tuples and strings have no element assignment.
def f():
    a = [1]
    a[1] = 2
    return a  # ERROR dynamic type error
