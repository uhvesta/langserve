# depset: element types, order and arguments.
load("//:common.bzl", "Info", "Other")

def _impl(ctx):
    d = depset(order = "preorder", transitive = [depset([1], order = "postorder")])  # ERROR analysis failure
    return []

r = rule(implementation = _impl, attrs = {
    "dep": attr.label(),
    "deps": attr.label_list(),
    "src": attr.label(allow_single_file = True),
})
