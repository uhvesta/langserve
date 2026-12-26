# Functions: a mutable default is shared and frozen with its module.
load(":a.bzl", "collect")

A = collect(1, [])
B = collect(2)  # ERROR cannot append to frozen default
