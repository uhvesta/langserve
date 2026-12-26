# Symbolic macros: a select for a non-configurable attribute.
load("//:m.bzl", "mac")

mac(name = "c", srcs = [], level = select({"//conditions:default": 1}))  # ERROR not configurable
