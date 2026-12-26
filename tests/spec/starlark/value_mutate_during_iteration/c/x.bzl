# Iteration: mutation from inside a comprehension body.
def f():
    a = [1, 2]
    return [a.pop() for _ in a]  # ERROR mutated during iteration
