# fail: stops evaluation wherever it is reached.
def f():
    return fail()  # ERROR dynamic type error
