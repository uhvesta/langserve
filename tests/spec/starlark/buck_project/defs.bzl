load("//xplat/internal:c10.bzl", "PLATFORMS")

def lib(name):
    if read_config("pt", "is_oss", "0") == "0":
        fail("no")
    cxx_library(
        name = name,
        srcs = glob(["*.cpp"]),
        platforms = PLATFORMS,
    )
