# Augmented assignments: the left side must be a simple target.
def f():
    a, b = 1, 2
    a, b += 1  # ERROR compound augmented target
    return a
