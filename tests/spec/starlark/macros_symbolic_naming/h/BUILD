# Symbolic macros: a target without the passed visibility is private to the macro's package.
load("//:defs.bzl", "hidden")

hidden(name = "t")
filegroup(name = "use", srcs = [":t"])  # ERROR not visible to the caller
