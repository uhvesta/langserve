# rule(): arguments and attribute names.
def _impl(ctx):
    return []

r = rule(_impl, attrs = {"a-b": attr.string()})  # ERROR bad definition
x = 1
