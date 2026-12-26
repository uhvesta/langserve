# DefaultInfo: the types of its arguments.
load("//:common.bzl", "Info", "Other")

def _impl(ctx):
    return [DefaultInfo(runfiles = [ctx.file.src])]  # ERROR analysis failure

r = rule(implementation = _impl, attrs = {
    "dep": attr.label(),
    "deps": attr.label_list(),
    "src": attr.label(allow_single_file = True),
})
