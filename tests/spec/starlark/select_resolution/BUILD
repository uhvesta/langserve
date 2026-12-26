# select: defaults, specialisation, concatenation and nesting in rules.
load(":defs.bzl", "show")

show(name = "s", s = "a" + select({"//c:opt": "o", "//conditions:default": "d"}), l = ["x"] + select({"//c:fast": ["f"]}) + select({"//c:opt": ["o"], "//conditions:default": []}))
show(name = "t", i = select({"//c:fast": None, "//c:opt": 2}), d = select({"//c:fast": {"a": "1"}}) | {"b": "2"})
filegroup(name = "f", srcs = select({
    "//c:opt": [],
    "//c:fast": ["a.txt"],
}))
