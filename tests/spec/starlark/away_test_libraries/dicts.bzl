load("@bazel_skylib//lib:dicts.bzl", "dicts")

SUM = dicts.add({"a": 1}, {"b": 2})["c"]  # ERROR no such key
