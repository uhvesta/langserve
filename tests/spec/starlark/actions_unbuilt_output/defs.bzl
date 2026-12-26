# ctx.actions: declaring without writing.
def _impl(ctx):
    out = ctx.actions.declare_file("never.txt")
    return [DefaultInfo(files = depset([out]))]

forgets = rule(implementation = _impl)
