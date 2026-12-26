# rule(): arguments and attribute names.
def _impl(ctx):
    return []

r = rule(_impl, attrs = {"name": attr.string()})  # ERROR bad definition
x = 1
