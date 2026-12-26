# Load statements: shadowing inside a function is allowed.
load("//:base.bzl", "value")

def f():
    value = "local"
    v = value
#   ^ type: string
    return [value for value in [v]]
