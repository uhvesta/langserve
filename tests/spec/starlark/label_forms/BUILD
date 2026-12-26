# Labels: every spelling of a target of this and another package.
filegroup(
    name = "all",
    srcs = [
        "root.txt",
        ":other",
        "//pkg",
#        ^ def: pkg/BUILD:4
        "//pkg:data.txt",
        "@//pkg:sub/deep.txt",
        "@@//pkg/nested:leaf",
#        ^ def: pkg/nested/BUILD:3
    ],
)
filegroup(name = "other")
exports_files(["root.txt"])
