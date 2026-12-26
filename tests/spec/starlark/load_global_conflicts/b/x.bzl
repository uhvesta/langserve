# Load statements: the same local name twice.
load("//:base.bzl", "value")
load("//:base.bzl", value = "other")  # ERROR name already loaded

def f():
    pass
