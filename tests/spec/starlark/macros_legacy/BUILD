# Legacy macros: plain functions that call rules from a BUILD file.
load(":m.bzl", "pair")

pair(name = "p")
V = [":p_a", ":p_b"]
filegroup(name = "all", srcs = V)
