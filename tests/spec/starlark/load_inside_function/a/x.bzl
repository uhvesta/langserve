# Load statements: nested load.
def f():
    load(":y.bzl", "g")  # ERROR load inside function
