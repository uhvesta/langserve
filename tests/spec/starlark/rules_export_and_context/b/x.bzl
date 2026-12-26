# Rules: targets cannot be declared while a .bzl file loads.
def _impl(ctx):
    return []

r = rule(implementation = _impl)
r(name = "x")  # ERROR rule called at load time
