# Augmented assignments: the local name is an alias of the frozen list.
load(":data.bzl", "L")

def f():
    mine = L
    mine += [3]  # ERROR frozen list
    return mine
