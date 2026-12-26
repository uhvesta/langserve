# attr functions: arguments of the wrong type.
def _impl(ctx):
    return []

A = attr.string(mandatory = "yes")  # ERROR bad definition
x = 1
