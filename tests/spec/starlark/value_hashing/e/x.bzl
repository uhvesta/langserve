# Hashing: builtin functions are not hashable in Bazel, unlike the specification.
G = len

def f():
    return {G: 1}  # ERROR bad call
