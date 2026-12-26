# fail: stops evaluation wherever it is reached.
def f():
    return fail(msg = "m", attr = "srcs")  # ERROR dynamic type error
