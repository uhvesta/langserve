# Providers: unknown fields, missing providers and frozen instances.
load("//:common.bzl", "leaf")
load(":x.bzl", "r")

leaf(name = "d")

r(name = "x", dep = ":d", deps = [":d"], src = "s.txt")
