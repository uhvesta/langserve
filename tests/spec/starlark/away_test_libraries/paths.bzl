load("@bazel_skylib//lib:paths.bzl", "paths")

BASE = paths.join("a", "b")[7]  # ERROR it is a/b
