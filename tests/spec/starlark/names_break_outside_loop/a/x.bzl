# Break and continue: no enclosing loop.
def f(x):
    if x:
        break  # ERROR break outside loop
