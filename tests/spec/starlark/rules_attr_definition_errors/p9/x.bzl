# attr functions: arguments of the wrong type.
def _impl(ctx):
    return []

A = attr.label(allow_files = "txt")  # ERROR bad definition
x = 1
