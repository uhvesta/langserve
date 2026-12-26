# repo_name: a dependency is known only by the chosen name.
filegroup(name = "a", srcs = ["@first//:alpha", "@beta"])
filegroup(name = "b", srcs = ["@alpha"])  # ERROR old name not visible (unlocated: "No repository visible as '@alpha'")
