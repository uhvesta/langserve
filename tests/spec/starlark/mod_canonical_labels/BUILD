# Canonical names: a module with one selected version is name plus sign.
load(":c.bzl", "check")

check()
filegroup(name = "g", srcs = ["@@common+//:common", "@common//:v1_2"])
filegroup(name = "h", srcs = ["@@common+1.2//:common"])  # ERROR no such canonical name
