# Break and continue: continue in a nested def does not see the outer loop.
def f():
    for i in range(3):
        def g():
            continue  # ERROR continue outside loop
