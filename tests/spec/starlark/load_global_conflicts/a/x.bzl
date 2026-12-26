# Load statements: global after load.
load("//:base.bzl", "value")

value = 2  # ERROR reassigns loaded name

def f():
    pass
