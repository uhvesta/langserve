# Rules: wrong values for string, int and bool attributes.
load("//:defs.bzl", "my_rule")

my_rule(name = "x", i = 2147483648)  # ERROR refused attribute
