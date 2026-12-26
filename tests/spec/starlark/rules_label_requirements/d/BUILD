# Rules: a non-executable target as executable.
load("//:defs.bzl", "consumer")

consumer(name = "x", run = "//:bare")  # ERROR not executable
