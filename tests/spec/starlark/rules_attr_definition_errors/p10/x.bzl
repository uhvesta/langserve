# attr functions: arguments of the wrong type.
def _impl(ctx):
    return []

A = attr.string(doc = 1)  # ERROR bad definition
x = 1
