# Labels: two targets depending on each other.
filegroup(name = "a", srcs = [":b"])  # ERROR dependency cycle
filegroup(name = "b", srcs = [":a"])
