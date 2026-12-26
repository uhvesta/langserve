# Version selection: a transitive request raises the version the root sees.
filegroup(name = "a", srcs = ["@common//:v1_2"])
filegroup(name = "b", srcs = ["@common//:v1_0"])  # ERROR selected version is 1.2
