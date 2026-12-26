# Dictionaries and sets: operator results keep their type.
def f():
    d = {"a": 1} | {"b": 2}
#   ^ type: dict
    d |= {"c": 3}
    s = set([1, 2])
    u = s | set([3])
#   ^ type: set
    i = s & set([2])
    m = s - i
    x = s ^ u
#   ^ type: set
    s |= set([9])
    s &= u
    s -= m
    s ^= i
    first = list(d)[0]
#   ^ type: string
    eq = set([1, 2]) == set([2, 1])
    ne = set([1]) != [1]
    return d, u, x, s, first, eq, ne
