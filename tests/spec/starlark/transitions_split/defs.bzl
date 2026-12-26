# Transitions: the shape of ctx.attr and ctx.split_attr under 1:1 and 1:2.
def _split(settings, attr):
    return {
        "opt": {"//command_line_option:compilation_mode": "opt"},
        "dbg": {"//command_line_option:compilation_mode": "dbg"},
    }

split = transition(implementation = _split, inputs = [], outputs = ["//command_line_option:compilation_mode"])

def _one(settings, attr):
    return {"//command_line_option:compilation_mode": "opt"}

single = transition(implementation = _one, inputs = [], outputs = ["//command_line_option:compilation_mode"])

def _node(ctx):
    return []

node = rule(implementation = _node)

def _fan(ctx):
    d = ctx.attr.dep
#   ^ type: list
    o = ctx.attr.one
#   ^ type: list
    s = ctx.split_attr.dep
#   ^ type: dict
    t = s["opt"]
#   ^ type: Target
    return []

fan = rule(implementation = _fan, attrs = {"dep": attr.label(cfg = split), "one": attr.label(cfg = single)})
