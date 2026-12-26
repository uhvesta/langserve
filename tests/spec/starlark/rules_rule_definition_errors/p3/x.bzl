# rule(): arguments and attribute names.
def _impl(ctx):
    return []

r = rule(_impl, attrs = {"a": "string"})  # ERROR bad definition
x = 1
