# Freezing a value: dict mutators on a loaded dict.
load("//:data.bzl", "D", "L", "NESTED", "T", "make")

def f():
    D.setdefault("z", 1)  # ERROR frozen value
