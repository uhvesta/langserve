# Providers: unknown fields, missing providers and frozen instances.

Info = provider(fields = ["a", "b"])
Other = provider()

def _leaf(ctx):
    return [Info(a = 1)]

leaf = rule(implementation = _leaf)
