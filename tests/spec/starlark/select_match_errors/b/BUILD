# select: two equal conditions that pick different values.
filegroup(name = "x", srcs = select({"//c:fast": ["a"], "//c:fast_again": ["b"]}))  # ERROR ambiguous
