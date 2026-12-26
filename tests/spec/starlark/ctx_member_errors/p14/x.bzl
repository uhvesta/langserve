# ctx: members that do not exist or are misused.
load("//:common.bzl", "Info", "Other")

def _impl(ctx):
    ctx.attr.deps.append(None)  # ERROR analysis failure
    return []

r = rule(implementation = _impl, attrs = {
    "dep": attr.label(),
    "deps": attr.label_list(),
    "src": attr.label(allow_single_file = True),
})
