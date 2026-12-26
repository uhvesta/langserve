# Freezing a value: list mutators on a loaded list.
load("//:data.bzl", "D", "L", "NESTED", "T", "make")

def f():
    L.remove(1)  # ERROR frozen value
