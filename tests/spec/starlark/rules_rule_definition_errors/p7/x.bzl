# rule(): arguments and attribute names.
def _impl(ctx):
    return []

r = rule(_impl, executable = "yes")  # ERROR bad definition
x = 1
