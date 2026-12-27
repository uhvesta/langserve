load(":defs.bzl", "check_all", "check_select")

check_all()
check_select(name = "fg", srcs = select({"//conditions:default": ["BUILD"]}))
