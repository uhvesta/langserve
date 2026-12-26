# Rules: a single-file attribute given a target without exactly one file.
load("//:defs.bzl", "consumer")

consumer(name = "x", one = "//:bare")  # ERROR not a single file
