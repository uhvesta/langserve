def check_elems(val):
    es = val.elems()
#   ^ type: list
    v = val
#   ^ type: string
    out = []
    for c in es:
        ch = c
#       ^ type: string
        out.append(ch)
    return (v, out)

def check_dict_methods(raw):
    d = json.decode(raw)
    ks = d.keys()
#   ^ type: list
    dd = d
#   ^ type: dict
    return (dd, ks)

def check_str_methods(s):
    ok = s.startswith("a")
#   ^ type: bool
    st = s.strip()
#   ^ type: string
    ss = s
#   ^ type: string
    return (ok, st, ss)

def check_struct_soundness():
    # User structs with callable fields named `keys`/`strip` must NOT be narrowed to dict/string.
    o = struct(keys = lambda: 42, strip = lambda: 7)
    a = o.keys()
    b = o.strip()
    return (a, b)
