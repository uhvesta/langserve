# Comprehensions: z belongs to the comprehension, so it is unassigned in clause two.
def g():
    z = [1]
    return [1 for x in [1] for y in z for z in ()]  # ERROR referenced before assignment
