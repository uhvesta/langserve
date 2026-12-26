# Rules: attributes every target accepts.
load("//:defs.bzl", "my_rule")

my_rule(
    name = "lib",
    deprecation = "old",
    features = ["f"],
    tags = ["manual", "local"],
    testonly = True,
    visibility = ["//visibility:public"],
    compatible_with = [],
    target_compatible_with = [],
)
my_rule(name = "a.b-c+d=e,f@g~h/i", s = None, sl = [], sld = {})
my_rule(name = "out", o = "gen/out.txt", ol = ["o1", "o2"], sld = {"a": []})
my_rule(name = "keys", sl = {"only": "keys"})
