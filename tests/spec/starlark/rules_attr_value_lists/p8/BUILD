# Rules: wrong values for list attributes.
load("//:defs.bzl", "my_rule")

my_rule(name = "x", labs = [":a", ":a"])  # ERROR refused attribute
