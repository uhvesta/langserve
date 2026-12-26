# Membership tests: any value may be asked of a list, tuple, dict or set.
def f():
    a = 1 in ["a"]
#   ^ type: bool
    b = [1] not in (1, 2)
    c = "bc" in "abcd"
    d = 1 in {"a": 1}
    e = 2 in range(3)
    g = None in set([1])
    h = "a" in range(3)
#   ^ type: bool
    return a, b, c, d, e, g, h
