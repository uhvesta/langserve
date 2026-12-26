# Labels: the short form //pkg means //pkg:pkg.
exports_files(["data.txt", "sub/deep.txt"])

filegroup(name = "pkg", srcs = [":sub/deep.txt", "sub/other.txt", "//:root.txt"], visibility = ["//visibility:public"])
