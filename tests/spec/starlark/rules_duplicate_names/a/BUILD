# Targets: two rules of one name.
load("//:defs.bzl", "my_rule")

my_rule(name = "x")
my_rule(name = "x")  # ERROR duplicate target
