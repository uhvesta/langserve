# Rules: an int outside the allowed values.
load("//:defs.bzl", "my_rule")

my_rule(name = "x", must = "m", level = 3, deps = ["//:f.txt"])  # ERROR value not allowed
