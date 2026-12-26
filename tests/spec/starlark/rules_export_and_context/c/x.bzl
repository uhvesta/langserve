# Rules: rule() belongs to .bzl initialization.
def _impl(ctx):
    return []

def make():
    return rule(implementation = _impl)  # ERROR rule in BUILD thread
