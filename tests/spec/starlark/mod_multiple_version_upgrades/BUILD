# multiple_version_override: a disallowed version moves up to the next allowed one.
filegroup(name = "a", srcs = ["@@common+1.5//:v1_5"])
filegroup(name = "b", srcs = ["@@common+1.0//:v1_0"])  # ERROR version 1.0 is gone
