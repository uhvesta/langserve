# Freezing a value: every operation that allocates gives a fresh value.
load(":data.bzl", "D", "L", "make")

def f():
    a = list(L)
    a.append(3)
    b = L + []
    b.append(3)
    c = L[:]
    c.append(3)
    d = dict(D)
    d["new"] = 1
    e = D | {}
    e["new"] = 1
    g = [x for x in L]
    g += [1]
    h = sorted(L)
    h.pop()
    i = L * 1
    i.clear()
    j = make()
    j.append(1)
    k = L
    k = k + [4]
    k.append(5)
    v = D.values()
    v.append(1)
    setdefault = D.setdefault("k", [])
    return len(a + b + c + g + i + j + k + v), d, e, setdefault
