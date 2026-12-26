# Subrules: declared in rule() and called with plain arguments.
def _impl(ctx, text, *, _tool):
    v = _tool
#   ^ type: Target
    c = type(ctx)
    n = ctx.label.name
#   ^ type: string
    return len(text)

measure = subrule(implementation = _impl, attrs = {"_tool": attr.label(default = "//:t.txt", allow_files = True)})

def _uses(ctx):
    v = measure("abc")
#   ^ type: int
    return []

uses = rule(implementation = _uses, subrules = [measure])
