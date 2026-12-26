# Hashing: values that may be keys.
def _g():
    pass

def f():
    d = {None: 1, True: 2, 3: 3, "s": 4, (1, ("a",)): 5, _g: 6, len: 7}
    v = d[(1, ("a",))]
#   ^ type: int
    return d[_g] + d[len] + v
