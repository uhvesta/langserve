# Iteration: adding to a set while looping over it.
def f():
    s = set([1])
    for v in s:
        s.add(v + 1)  # ERROR mutated during iteration
