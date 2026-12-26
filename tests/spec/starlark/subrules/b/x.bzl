# Subrules: a public attribute.
def _impl(ctx):
    pass

s = subrule(implementation = _impl, attrs = {"tool": attr.label(default = "//:t.txt")})  # ERROR public attribute
