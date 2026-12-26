# Rules: values of every attribute kind.
load(":kinds.bzl", "kinds")

kinds(
    name = "full",
    s = "x",
    i = -3,
    b = 1,
    sl = ["a"] + ["b"],
    il = [1, 2],
    sd = {"k": "v"},
    sld = {"k": ["v"]},
    lab = ":a.txt",
    labs = ["a.txt", "//:b.txt"],
    lkd = {"a.txt": "one"},
    none = None,
    one = "a.txt",
    out = "full.out",
    sdl = {"k": ["a.txt"]},
)
