# Freezing a value: everything reachable from a global is frozen.
load("//:data.bzl", "D", "L", "NESTED", "T", "make")

def f():
    NESTED[0]["a"].append(1)  # ERROR frozen value
