# Targets: an output file with the name of a rule.
load("//:defs.bzl", "my_rule")

my_rule(name = "x")
my_rule(name = "y", o = "x")  # ERROR output clashes with target
