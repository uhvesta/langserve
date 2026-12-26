# rule(): arguments and attribute names.
def _impl(ctx):
    return []

r = rule(_impl, attrs = {"_dep": attr.label()}, bogus = 1)  # ERROR bad definition
x = 1
