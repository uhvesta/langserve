load(":defs.bzl", "apple_rule", "cpp_rule", "fail_rule", "setup")

setup(name = "s")
cpp_rule(name = "c")
apple_rule(name = "a")
fail_rule(name = "f", dep = ":c")
