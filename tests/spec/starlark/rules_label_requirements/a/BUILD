# Rules: a dependency without the required provider.
load("//:defs.bzl", "consumer")

consumer(name = "x", info = "//:bare")  # ERROR missing provider
