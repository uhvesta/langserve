# attr functions: parameters that a kind does not have.
def _impl(ctx):
    return []

A = attr.label_list(allow_single_file = True)  # ERROR bad definition
x = 1
