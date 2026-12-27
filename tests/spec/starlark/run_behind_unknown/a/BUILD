# The test looks at a target that is not there.
load("//:defs.bzl", "some_test", "w")

w(name = "w", out = "w.txt", odd = True)

w(name = "v", out = "v.txt")

some_test(name = "s_test", target_under_test = ":vv")  # ERROR vv

some_test(name = "r_test", target_under_test = ":v")
