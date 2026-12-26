# Rules: constraints declared on attributes.
def _impl(ctx):
    return []

my_rule = rule(
    implementation = _impl,
    attrs = {
        "must": attr.string(mandatory = True),
        "mode": attr.string(default = "slow", values = ["slow", "fast"]),
        "level": attr.int(default = 1, values = [1, 2]),
        "deps": attr.label_list(allow_empty = False, allow_files = True),
    },
)
