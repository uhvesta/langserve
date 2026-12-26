# Freezing a value: everything reachable from a global is frozen.
load("//:data.bzl", "D", "L", "NESTED", "T", "make")

def f():
    D["k"].append(2)  # ERROR frozen value
