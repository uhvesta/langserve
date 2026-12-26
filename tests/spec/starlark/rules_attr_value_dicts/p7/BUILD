# Rules: wrong values for dict attributes.
load("//:defs.bzl", "my_rule")

my_rule(name = "x", lkd = {":a": "1", "a": "2"})  # ERROR refused attribute
