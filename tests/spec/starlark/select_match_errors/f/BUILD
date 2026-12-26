# select: a missing condition label.
filegroup(name = "x", srcs = select({"//c:ghost": [], "//conditions:default": []}))  # ERROR no such condition
