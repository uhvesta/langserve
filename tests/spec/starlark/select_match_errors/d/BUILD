# select: a custom message.
filegroup(name = "x", srcs = select({"//c:opt": []}, no_match_error = "only opt"))  # ERROR no matching condition
