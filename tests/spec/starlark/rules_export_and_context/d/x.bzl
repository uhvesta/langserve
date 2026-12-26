# Rules: no targets during analysis.
def _inner(ctx):
    return []

inner = rule(implementation = _inner)

def _outer(ctx):
    inner(name = "late")  # ERROR rule called in analysis
    return []

outer = rule(implementation = _outer)
