# Subrules: calling an undeclared one.
load("//:defs.bzl", "measure")

def _r(ctx):
    measure("x")  # ERROR subrule not declared
    return []

r = rule(implementation = _r)
