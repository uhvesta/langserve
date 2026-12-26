# Providers: field access through dependencies.
Info = provider(doc = "d", fields = ["value", "items"])
Open = provider()

def _init(name, size = 1):
    return {"name": name, "size": size * 2}

Sized, _new_sized = provider(fields = ["name", "size"], init = _init)

def _leaf(ctx):
    return [
        Info(value = ctx.label.name, items = depset([ctx.label.name])),
        Sized("s", size = 2),
    ]

leaf = rule(implementation = _leaf)

def _top(ctx):
    dep = ctx.attr.deps[0]
    has = Info in dep
#   ^ type: bool
    open_ = Open in dep
    info = dep[Info]
#   ^ type: struct
    v = info.value
#   ^ type: string
    s = dep[Sized].size
#   ^ type: int
    raw = _new_sized(name = "raw", size = 5)
    w = raw.size
#   ^ type: int
    merged = depset(transitive = [d[Info].items for d in ctx.attr.deps])
#   ^ type: depset
    flat = merged.to_list()
#   ^ type: list
    extra = Open(anything = 1, other = "x")
    n = extra.anything
#   ^ type: int
    d = dep[DefaultInfo]
    files = d.files
#   ^ type: depset
    return [DefaultInfo(files = d.files), extra, info]

top = rule(implementation = _top, attrs = {"deps": attr.label_list(providers = [Info, Sized])})
