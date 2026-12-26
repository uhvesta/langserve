# Transitions: a split transition turns one dependency into several.
load(":defs.bzl", "fan", "node")

node(name = "n")
fan(name = "f", dep = ":n", one = ":n")
