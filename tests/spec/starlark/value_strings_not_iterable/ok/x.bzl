# Strings: elems, split and indexing with range.
def f():
    a = [c for c in "abc".elems()]
    b = [p for p in "a,b".split(",")]
    c = ["abc"[i] for i in range(len("abc"))]
    x = a[0]
#   ^ type: string
    return a, b, c, x
