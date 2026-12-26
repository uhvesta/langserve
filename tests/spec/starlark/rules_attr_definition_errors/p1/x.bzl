# attr functions: arguments of the wrong type.
def _impl(ctx):
    return []

A = attr.int(default = "1")  # ERROR bad definition
x = 1
