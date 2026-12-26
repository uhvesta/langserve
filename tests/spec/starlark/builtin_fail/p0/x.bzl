# fail: stops evaluation wherever it is reached.
def f():
    return fail("boom")  # ERROR dynamic type error
