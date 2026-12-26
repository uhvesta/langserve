# Repository mapping: a Label keeps its meaning, a string is read where the target is declared.
load("@maker//:defs.bzl", "mine", "theirs")

mine(name = "ok")
theirs(name = "bad")  # ERROR c is not visible here (unlocated: "No repository visible as '@c'")
