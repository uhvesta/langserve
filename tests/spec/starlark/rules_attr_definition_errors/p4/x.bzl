# attr functions: arguments of the wrong type.
def _impl(ctx):
    return []

A = attr.string_list(default = [1])  # ERROR bad definition
x = 1
