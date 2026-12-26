# alias: providers pass through, visibility is that of the alias.
load(":defs.bzl", "gives", "wants")

gives(name = "real")
alias(name = "a1", actual = ":real")
alias(name = "a2", actual = ":a1")
wants(name = "w", dep = ":a2")
