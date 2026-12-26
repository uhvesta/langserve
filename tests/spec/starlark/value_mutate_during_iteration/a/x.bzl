# Iteration: append during the loop.
def f():
    a = [1]
    for v in a:
        a.append(v)  # ERROR mutated during iteration
