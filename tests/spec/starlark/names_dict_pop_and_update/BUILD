load(":defs.bzl", "read_info", "use_info", "wrap")

wrap(name = "w", items = ["a"])
use_info(name = "u")
read_info(name = "r", dep = ":u")
