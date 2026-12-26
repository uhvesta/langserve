# attr functions: arguments of the wrong type.
def _impl(ctx):
    return []

A = attr.label(providers = "x")  # ERROR bad definition
x = 1
