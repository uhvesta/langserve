# Glob: recursion, exclusion, subpackages and empty results.
load(":check.bzl", "check")

check("top", glob(["*.txt"]), ["a.txt", "b.txt"])
check("deep", glob(["**/*.txt"], exclude = ["b*"]), ["a.txt", "dir/c.txt"])
check("none", glob(["*.none"], allow_empty = True), [])
check("some", glob(include = ["*.none", "a.*"], allow_empty = True), ["a.txt"])
check("dirs", glob(["dir"], exclude_directories = 0), ["dir"])
X = glob(["*.txt"])[0]
filegroup(name = "g", srcs = glob(["**"]))
