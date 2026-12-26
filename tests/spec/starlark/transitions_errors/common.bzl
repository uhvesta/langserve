# Transitions: rule factory used by the packages below.
def _noop(ctx):
    return []

def make(t):
    return {"implementation": _noop, "cfg": t}
