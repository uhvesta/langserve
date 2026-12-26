# attr functions: arguments of the wrong type.
def _impl(ctx):
    return []

A = attr.string_dict(default = {"a": 1})  # ERROR bad definition
x = 1
