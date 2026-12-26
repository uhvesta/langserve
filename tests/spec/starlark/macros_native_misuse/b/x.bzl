# Macros: rules need the native. prefix.
def f():
    filegroup(name = "x")  # ERROR filegroup undefined in bzl
