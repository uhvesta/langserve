load(":defs.bzl", "cons", "declare_cfg", "my_test", "opt_doc", "pick", "prod")

declare_cfg(name = "cfg", major = "1", minor = "2", val = "x")
pick(name = "p", src = "BUILD")
opt_doc(doc = "hi")
prod(name = "pr")
cons(name = "co", dep = ":pr")
my_test(name = "t")
