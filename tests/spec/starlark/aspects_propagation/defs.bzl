# Aspects: a provider computed over the graph.
Names = provider(fields = ["all"])

def _aspect(target, ctx):
    t = type(target)
    deps = getattr(ctx.rule.attr, "deps", [])
    k = ctx.rule.kind
#   ^ type: string
    n = target.label.name
#   ^ type: string
    return [Names(all = depset([n], transitive = [d[Names].all for d in deps]))]

names = aspect(implementation = _aspect, attr_aspects = ["deps"])

def _node(ctx):
    return []

node = rule(implementation = _node, attrs = {"deps": attr.label_list()})

def _report(ctx):
    got = ctx.attr.roots[0][Names].all.to_list()
    first = got[0]
#   ^ type: string
    return []

report = rule(implementation = _report, attrs = {"roots": attr.label_list(aspects = [names])})
