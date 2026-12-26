# depset: element types, order and arguments.

Info = provider(fields = ["a", "b"])
Other = provider()

def _leaf(ctx):
    return [Info(a = 1)]

leaf = rule(implementation = _leaf)
