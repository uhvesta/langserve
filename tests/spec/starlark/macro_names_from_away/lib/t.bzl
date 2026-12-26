load("@tables//:names.bzl", "NAMES")

def targets():
    for n in NAMES:
        native.filegroup(name = n, visibility = ["//visibility:public"])
