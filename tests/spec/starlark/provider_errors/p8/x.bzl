# Providers: unknown fields, missing providers and frozen instances.
load("//:common.bzl", "Info", "Other")

def _impl(ctx):
    x = Info in ctx.attr.deps[0].label  # ERROR analysis failure
    return []

r = rule(implementation = _impl, attrs = {
    "dep": attr.label(),
    "deps": attr.label_list(),
    "src": attr.label(allow_single_file = True),
})
