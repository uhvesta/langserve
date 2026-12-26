# Rules: mandatory attributes, allowed values and non-empty lists.
load(":defs.bzl", "my_rule")

my_rule(name = "ok", must = "m", mode = "fast", level = 2, deps = ["f.txt"])
my_rule(name = "ok2", must = "", deps = ["f.txt"])
