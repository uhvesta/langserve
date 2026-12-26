# select: a chosen value of the wrong type.
filegroup(name = "x", srcs = select({"//conditions:default": "a"}))  # ERROR string for label list
