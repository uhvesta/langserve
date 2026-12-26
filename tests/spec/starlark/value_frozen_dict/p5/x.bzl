# Freezing a value: dict mutators on a loaded dict.
load("//:data.bzl", "D", "L", "NESTED", "T", "make")

def f():
    D.update(a = 1)  # ERROR frozen value
