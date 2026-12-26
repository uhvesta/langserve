# Freezing a value: list mutators on a loaded list.
load("//:data.bzl", "D", "L", "NESTED", "T", "make")

def f():
    L.clear()  # ERROR frozen value
