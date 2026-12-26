# Aspects: collected along attributes, visible on the dependency.
load(":defs.bzl", "node", "report")

node(name = "a")
node(name = "b", deps = [":a"])
report(name = "r", roots = [":b"])
