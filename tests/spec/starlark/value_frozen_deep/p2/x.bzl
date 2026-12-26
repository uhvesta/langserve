# Freezing a value: everything reachable from a global is frozen.
load("//:data.bzl", "D", "L", "NESTED", "T", "make")

def f():
    T[1]["a"] = 1  # ERROR frozen value
