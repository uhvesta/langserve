# Aspects: reading what the aspect did not provide.
P = provider()

def _aspect(target, ctx):
    return []

silent = aspect(implementation = _aspect)

def _node(ctx):
    return []

node = rule(implementation = _node)

def _report(ctx):
    return [ctx.attr.roots[0][P]]  # ERROR provider absent

report = rule(implementation = _report, attrs = {"roots": attr.label_list(aspects = [silent])})
