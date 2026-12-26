# Sets: methods accept any iterable.
def f():
    s = set([1])
    a = s.union([2], (3,))
#   ^ type: set
    b = s.difference([1])
    c = s.issubset([1, 2])
#   ^ type: bool
    s.update([4], {5: 0})
    return a, b, c, s
