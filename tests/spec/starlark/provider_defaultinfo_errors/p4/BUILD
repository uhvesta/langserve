# DefaultInfo: the types of its arguments.
load("//:common.bzl", "leaf")
load(":x.bzl", "r")

leaf(name = "d")

r(name = "x", dep = ":d", deps = [":d"], src = "s.txt")
