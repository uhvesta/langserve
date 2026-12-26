# ctx: members that do not exist or are misused.
load("//:common.bzl", "leaf")
load(":x.bzl", "r")

leaf(name = "d")

r(name = "x", dep = ":d", deps = [":d"], src = "s.txt")
