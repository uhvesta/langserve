# ctx.actions: argument types.
load("//:common.bzl", "Info", "Other")

def _impl(ctx):
    ctx.actions.args().add(1, 2, 3, 4)  # ERROR analysis failure
    return []

r = rule(implementation = _impl, attrs = {
    "dep": attr.label(),
    "deps": attr.label_list(),
    "src": attr.label(allow_single_file = True),
})
