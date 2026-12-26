# Rule implementation: what may be returned.
load("//:common.bzl", "leaf")
load(":x.bzl", "r")

leaf(name = "d")

r(name = "x", dep = ":d", deps = [":d"], src = "s.txt")  # ERROR bad result
