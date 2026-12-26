# Freezing a value: list mutators on a loaded list.
load("//:data.bzl", "D", "L", "NESTED", "T", "make")

def f():
    L.insert(0, 1)  # ERROR frozen value
