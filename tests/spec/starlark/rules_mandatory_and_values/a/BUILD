# Rules: a mandatory attribute left out.
load("//:defs.bzl", "my_rule")

my_rule(name = "x", deps = ["//:f.txt"])  # ERROR missing mandatory
