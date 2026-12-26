# Repository names: only direct dependencies are visible.
filegroup(name = "a", srcs = ["@alpha"])
filegroup(name = "c", srcs = ["@common"])  # ERROR not a direct dependency (unlocated: "No repository visible as '@common'")
