# Rules: a source file where only rules may stand.
load("//:defs.bzl", "consumer")

consumer(name = "x", rules_only = ["//:a.cc"])  # ERROR file not allowed
