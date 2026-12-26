# attr functions: arguments of the wrong type.
def _impl(ctx):
    return []

A = attr.string_list(default = "a")  # ERROR bad definition
x = 1
