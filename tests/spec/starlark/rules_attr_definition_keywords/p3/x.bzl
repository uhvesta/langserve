# attr functions: parameters that a kind does not have.
def _impl(ctx):
    return []

A = attr.int(allow_empty = False)  # ERROR bad definition
x = 1
