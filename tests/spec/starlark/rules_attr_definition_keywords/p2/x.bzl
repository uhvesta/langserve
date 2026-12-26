# attr functions: parameters that a kind does not have.
def _impl(ctx):
    return []

A = attr.bool(values = [True])  # ERROR bad definition
x = 1
