# Assignments: the value must be a sequence of the right length.
def f():
    [(a, b)] = [[1]]
    return a  # ERROR dynamic type error
