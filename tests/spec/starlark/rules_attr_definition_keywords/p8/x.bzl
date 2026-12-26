# attr functions: parameters that a kind does not have.
def _impl(ctx):
    return []

A = attr.string_list(mandatory = True, default = 5)  # ERROR bad definition
x = 1
