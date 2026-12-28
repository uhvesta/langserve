def lib(name):
    if read_config("a", "b"):  # ERROR not Bazel's
        pass
    glob(["*.c"])  # ERROR native.glob here
    native.filegroup(name = name)
