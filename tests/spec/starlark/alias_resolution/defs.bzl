# alias: the dependency keeps the label of the real target.
I = provider(fields = ["x"])

def _gives(ctx):
    return [I(x = 1)]

def _wants(ctx):
    t = ctx.attr.dep
#   ^ type: Target
    v = t[I].x
#   ^ type: int
    if t.label.name != "real":
        fail(t.label)
    return []

gives = rule(implementation = _gives)
wants = rule(implementation = _wants, attrs = {"dep": attr.label(providers = [I])})
