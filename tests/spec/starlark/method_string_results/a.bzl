# Built-in methods: the result type of each string method.
def f():
    a = "aB c".capitalize()
#   ^ type: string
    b = "aa".count("a", 0, 1)
#   ^ type: int
    c = "ab".elems()
#   ^ type: list
    d = "ab".endswith(("a", "b"))
#   ^ type: bool
    e = "ab".find("b")
#   ^ type: int
    g = "{}".format(1)
#   ^ type: string
    h = "ab".index("b")
#   ^ type: int
    i = "a1".isalnum()
#   ^ type: bool
    j = ",".join(["a"])
#   ^ type: string
    k = "ab".partition("x")
#   ^ type: tuple
    l = "ab".rpartition("a")
#   ^ type: tuple
    m = "a b".rsplit(" ", 1)
#   ^ type: list
    n = "a\nb".splitlines()
#   ^ type: list
    o = "ab".removeprefix("a")
#   ^ type: string
    p = "ab".removesuffix("b")
#   ^ type: string
    q = "ab".replace("a", "c", 1)
#   ^ type: string
    r = " a ".strip().title()
#   ^ type: string
    s = "ab".lstrip("a")
#   ^ type: string
    t = "ab".rfind("z")
#   ^ type: int
    u = "Ab".istitle()
#   ^ type: bool
    v = "ab".startswith("b", 1)
#   ^ type: bool
    w = "a,b".split(",")[0].upper()
#   ^ type: string
    x = "ab".partition("b")[1]
#   ^ type: string
    return [a, b, c, d, e, g, h, i, j, k, l, m, n, o, p, q, r, s, t, u, v, w, x]
