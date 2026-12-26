# Macros: glob is not a global of .bzl files.
def f():
    return glob(["*"])  # ERROR glob undefined in bzl
