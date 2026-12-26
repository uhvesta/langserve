# Labels: a package inside a package.
filegroup(
    name = "leaf",
    srcs = ["//pkg"],
#            ^ def: pkg/BUILD:4
    visibility = ["//:__pkg__"],
)
