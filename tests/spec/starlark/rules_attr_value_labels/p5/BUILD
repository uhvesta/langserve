# Rules: values that are not labels or output names.
load("//:defs.bzl", "my_rule")

my_rule(name = "x", o = "//other:f")  # ERROR refused attribute
