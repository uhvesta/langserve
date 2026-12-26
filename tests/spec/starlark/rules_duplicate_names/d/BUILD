# Targets: a native rule clashes with a Starlark one.
load("//:defs.bzl", "my_rule")

my_rule(name = "x")
filegroup(name = "x")  # ERROR duplicate target
