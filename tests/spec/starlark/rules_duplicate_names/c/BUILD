# Targets: two rules writing the same output.
load("//:defs.bzl", "my_rule")

my_rule(name = "x", o = "f.txt")
my_rule(name = "y", ol = ["f.txt"])  # ERROR duplicate output
