# What is known of a package although some condition in a macro is not.
def _w_impl(ctx):
    out = ctx.outputs.out
    ctx.actions.write(output = ctx.outputs.oux if ctx.attr.odd else out, content = "x")  # ERROR oux
    return [DefaultInfo(files = depset([out]))]

w = rule(implementation = _w_impl, attrs = {"out": attr.output(mandatory = True), "odd": attr.bool()})

def _t_impl(_ctx):
    return []

def make_test(settings):
    kwargs = {}
    if settings:
        kwargs["cfg"] = analysis_test_transition(settings = settings)
    return rule(
        implementation = _t_impl,
        attrs = {"target_under_test": attr.label(mandatory = True, **kwargs)},
        analysis_test = True,
        test = True,
    )

some_test = make_test({"//command_line_option:stamp": "1"})
