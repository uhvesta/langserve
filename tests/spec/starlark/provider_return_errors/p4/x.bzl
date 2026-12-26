# Rule implementation: what may be returned.
load("//:common.bzl", "Info", "Other")

def _impl(ctx):
    return [DefaultInfo(), DefaultInfo()]

r = rule(implementation = _impl, attrs = {
    "dep": attr.label(),
    "deps": attr.label_list(),
    "src": attr.label(allow_single_file = True),
})
