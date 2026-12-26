# Symbolic macros: a target outside the macro namespace cannot be analyzed.
load("//:defs.bzl", "bad")

bad(name = "m")  # ERROR badly named target
filegroup(name = "use", srcs = [":other"])
