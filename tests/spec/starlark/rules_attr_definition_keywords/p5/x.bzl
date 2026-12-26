# attr functions: parameters that a kind does not have.
def _impl(ctx):
    return []

A = attr.label(executable = True)  # ERROR bad definition
x = 1
