# Rules: relative and Label() defaults are resolved in this package and repository.
def _impl(ctx):
    t = ctx.attr._tool
#   ^ type: Target
    n = t.label.package
#   ^ type: string
    if n != "tools" or ctx.attr.other.label.package != "tools":
        fail(n)
    if ctx.attr._lazy.label.name != "extra.txt":
        fail("lazy")
    return []

uses_tool = rule(
    implementation = _impl,
    attrs = {
        "_tool": attr.label(default = "tool.txt", allow_single_file = True),
        "other": attr.label(default = Label(":tool.txt"), allow_files = True),
        "_lazy": attr.label(default = "//tools:extra.txt", allow_files = True),
    },
)
