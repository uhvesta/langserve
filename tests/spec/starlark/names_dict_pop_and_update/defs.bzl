# Dict pop and update: kwargs.pop, kwargs.update, dict comprehension + pop.
def _wrap(name, **kwargs):
    items = kwargs.pop("items", None)
#   ^ type: list
    lbl = kwargs.pop("lbl", Label("//:BUILD"))
#   ^ type: Label
    _gen_tags(**kwargs)
    return [name, items, lbl]

def wrap(name, **kwargs):
    return _wrap(name, **kwargs)

Info = provider(fields = ["name", "get_name"])

def _init_info(**kwargs):
    self = struct(**kwargs)
    kwargs.update(get_name = lambda: self.name)
    return kwargs

def make_info(**kwargs):
    return Info(**_init_info(**kwargs))

def _use_info(ctx):
    return [make_info(name = "hi")]

use_info = rule(implementation = _use_info)

def _read_info(ctx):
    info = ctx.attr.dep[Info]
    n = info.name
#   ^ type: string
    fn = info.get_name
#   ^ type: function
    return [DefaultInfo()] if n and fn else []

read_info = rule(implementation = _read_info, attrs = {"dep": attr.label()})

def _gen_tags(**kwargs):
    args = {k: kwargs.get(k) for k in ["tags"] if k in kwargs}
    tags = args.pop("tags", [])
#   ^ type: list
    tags = tags + ["manual"]
#   ^ type: list
    return tags
