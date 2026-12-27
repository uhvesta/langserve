load(":defs.bzl", "check_json_dict", "tr")

def _impl(ctx):
    check_json_dict(ctx.attr.raw)
    return [DefaultInfo()]

_r_kwargs = {
    "implementation": _impl,
    "attrs": {
        "raw": attr.string(default = "{}"),
        "compilation_mode": attr.string(default = ""),
        "platform": attr.label(),
    },
    "cfg": tr,
}

r = rule(**_r_kwargs)
