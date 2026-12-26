# attr functions: parameters that a kind does not have.
def _impl(ctx):
    return []

A = attr.string(default = None, mandatory = 1)  # ERROR bad definition
x = 1
