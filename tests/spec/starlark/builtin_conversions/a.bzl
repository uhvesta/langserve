# Built-in functions: bool, int, float, str, repr and type.
def f():
    a = int("21")
#   ^ type: int
    b = int("-0x1f", 16)
#   ^ type: int
    c = int("0b111", 0)
#   ^ type: int
    d = int(True)
#   ^ type: int
    e = int(-2.9)
#   ^ type: int
    g = float("1.5")
#   ^ type: float
    h = float("-inf")
#   ^ type: float
    i = float(True)
#   ^ type: float
    j = bool()
#   ^ type: bool
    k = str(1.0)
#   ^ type: string
    l = repr([1, "x"])
#   ^ type: string
    m = type(1)
#   ^ type: string
    n = abs(-3)
#   ^ type: int
    o = abs(-3.5)
#   ^ type: float
    p = hash("a")
#   ^ type: int
    q = str(len)
#   ^ type: string
    r = int("z", 36)
#   ^ type: int
    return [a, b, c, d, e, g, h, i, j, k, l, m, n, o, p, q, r]
