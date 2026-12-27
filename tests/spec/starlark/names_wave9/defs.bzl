def _tr_impl(settings, attr):
    cm = attr.compilation_mode
#   ^ type: string
    pl = attr.platform
#   ^ type: Label | NoneType
    return settings

tr = transition(
    implementation = _tr_impl,
    inputs = [],
    outputs = [],
)

def check_json_dict(raw):
    d = json.decode(raw)
    d.setdefault("mode", "0644")
    x = d
#   ^ type: dict
    g = d.get
#   ^ type: builtin_function_or_method
    return (x, g)
