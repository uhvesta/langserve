# the local module's targets, using its own repository mapping
filegroup(name = "vendored", srcs = [":inner", "@common"], visibility = ["//visibility:public"])
filegroup(name = "inner")
exports_files(["f.txt"])
