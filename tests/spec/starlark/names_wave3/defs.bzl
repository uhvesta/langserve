def check_dict():
    d = dict({"a": 1, "b": "x"})
    d2 = dict(d)
    a = d2["a"]
#   ^ type: int
    b = d2["b"]
#   ^ type: string
    return (a, b)

def check_select(name, srcs):
    native.filegroup(name = name, srcs = srcs)
    r = native.existing_rule(name)["srcs"]
#   ^ type: tuple
    return r

def _add_all(xs):
    xs.append("ok")

def check_mut():
    out = []
    _add_all(out)
    first = out[0]
#   ^ type: string
    return first

def check_bound():
    items = []
    push = items.append
    push(42)
    top = items[0]
#   ^ type: int
    return top

def check_all():
    return (check_dict(), check_mut(), check_bound())
