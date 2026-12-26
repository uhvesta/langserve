# Rules: a rule with typed attributes.
def _impl(ctx):
    for f in ctx.outputs.ol + ([ctx.outputs.o] if ctx.attr.o else []):
        ctx.actions.write(f, "")
    return []

my_rule = rule(
    implementation = _impl,
    attrs = {
        "s": attr.string(),
        "i": attr.int(),
        "b": attr.bool(),
        "sl": attr.string_list(),
        "il": attr.int_list(),
        "sd": attr.string_dict(),
        "sld": attr.string_list_dict(),
        "lab": attr.label(),
        "labs": attr.label_list(),
        "lkd": attr.label_keyed_string_dict(),
        "o": attr.output(),
        "ol": attr.output_list(),
    },
)
