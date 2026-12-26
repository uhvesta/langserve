# Functions: defaults, varargs, keyword-only and kwargs together.
def f(a, b = 2, *args, c, d = 4, **kwargs):
    return (a, b, args, c, d, kwargs)

def g(a, *, b = 1):
    return a + b

def run():
    r1 = f(1, c = 3)
#   ^ type: tuple
    r2 = f(1, 2, 3, 4, c = 5, z = 6)
    r3 = f(c = 1, a = 0)
    r4 = f(1, c = 3, *[7, 8])
    r5 = f(*[1], **{"c": 2, "not an identifier": 3})
    r6 = f(1, **dict(b = 3, c = 2, d = 1))
    r7 = g(*[1], **{})
    r8 = g(b = 2, a = 1)
    args = r2[2]
#   ^ type: tuple
    kw = r5[5]
#   ^ type: dict
    if args != (3, 4) or r4[2] != (8,) or r4[1] != 7:
        fail(r1, r3, r6, r7, r8)
