# rule(): arguments and attribute names.
def _impl(ctx):
    return []

r = rule(_impl, provides = [1])  # ERROR bad definition
x = 1
