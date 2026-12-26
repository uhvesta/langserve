# Rules: a string outside the allowed values.
load("//:defs.bzl", "my_rule")

my_rule(name = "x", must = "m", mode = "medium", deps = ["//:f.txt"])  # ERROR value not allowed
