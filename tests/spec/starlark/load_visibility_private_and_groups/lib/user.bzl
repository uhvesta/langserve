# Load visibility: the same package may load a private module.
load(":private.bzl", "P")

U = P
