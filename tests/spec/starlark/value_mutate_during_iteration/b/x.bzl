# Iteration: insertion during the loop.
def f():
    d = {"a": 1}
    for k in d:
        d[k + "x"] = 1  # ERROR mutated during iteration
