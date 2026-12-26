# select: a condition that is not a config_setting.
filegroup(name = "t")
filegroup(name = "x", srcs = select({":t": [], "//conditions:default": []}))  # ERROR not a condition
