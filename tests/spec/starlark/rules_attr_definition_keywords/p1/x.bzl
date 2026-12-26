# attr functions: parameters that a kind does not have.
def _impl(ctx):
    return []

A = attr.label(values = ["a"])  # ERROR bad definition
x = 1
