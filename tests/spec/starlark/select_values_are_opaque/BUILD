# select: a macro can pass it through but sees only the type.
load(":m.bzl", "wrap")

wrap(name = "w", srcs = select({"//conditions:default": ["a.txt"]}))
