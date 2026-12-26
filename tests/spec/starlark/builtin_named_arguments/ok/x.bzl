# Built-in functions: the named parameters that are accepted.
def f():
    a = sorted([2, 1], reverse = True)
    b = sorted(["bb", "a"], key = len, reverse = False)
    c = max([1, 2], key = lambda x: -x)
#   ^ type: int
    print("a", "b", sep = ", ")
    d = dict(x = 1, sep = 2, key = 3)
    return a, b, c, d
