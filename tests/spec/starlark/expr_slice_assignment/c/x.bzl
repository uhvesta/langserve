# Assignments: not an assignable expression.
def f():
    len([]) = 1  # ERROR cannot assign to a call
