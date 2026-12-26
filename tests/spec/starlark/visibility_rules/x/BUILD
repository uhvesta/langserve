# Visibility: private targets and files.
filegroup(name = "u", srcs = ["//lib:priv"])  # ERROR not visible
filegroup(name = "v", srcs = ["//lib:f.txt"])  # ERROR not visible
filegroup(name = "w", srcs = ["//lib:sibling"])  # ERROR not visible
