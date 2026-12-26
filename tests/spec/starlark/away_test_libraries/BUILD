load("@rules_python//python:defs.bzl", "py_test")
load(":t.bzl", "r", "sad", "suite", "t_test")

filegroup(name = "f", srcs = ["BUILD"])

r(name = "r")

sad(name = "sad", tags = ["manual"])

suite(name = "s")

t_test(name = "t_test", target_under_test = ":r")

t_test(name = "u_test", target_under_tes = ":r")  # ERROR no such attribute

py_test(name = "p_test", srcs = ["p_test.py"], some_new_attribute = 1)

py_test(name = "q_test", srcs = ["p_test.py"])  # ERROR no q_test.py

py_test(name = "p2", srcs = ["p_test.py"], main = "p_test.py", dep = [])  # ERROR deps is meant
