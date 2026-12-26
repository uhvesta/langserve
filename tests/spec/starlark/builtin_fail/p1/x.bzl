# fail: stops evaluation wherever it is reached.
def f():
    return fail("a", 1, [2])  # ERROR dynamic type error
