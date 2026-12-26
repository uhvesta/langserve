# Rules: one attribute of every kind, and the Starlark type each has in ctx.attr.
def _impl(ctx):
    a = ctx.attr
#   ^ type: struct
    v = a.s
#   ^ type: string
    v = a.i
#   ^ type: int
    v = a.b
#   ^ type: bool
    v = a.sl
#   ^ type: list
    v = a.il
#   ^ type: list
    v = a.sd
#   ^ type: dict
    v = a.sld
#   ^ type: dict
    v = a.lab
#   ^ type: Target
    v = a.labs
#   ^ type: list
    v = a.lkd
#   ^ type: dict
    v = a.none
#   ^ type: NoneType
    v = ctx.label
#   ^ type: Label
    v = a.lab.label.name
#   ^ type: string
    v = ctx.files.labs
#   ^ type: list
    v = ctx.file.one
#   ^ type: File
    v = ctx.outputs.out
#   ^ type: File
    v = a.out
#   ^ type: Label
    v = ctx.attr.name
#   ^ type: string
    v = a.sdl
#   ^ type: dict
    ctx.actions.write(ctx.outputs.out, a.s)
    return []

kinds = rule(
    implementation = _impl,
    attrs = {
        "s": attr.string(default = "d"),
        "i": attr.int(),
        "b": attr.bool(),
        "sl": attr.string_list(),
        "il": attr.int_list(),
        "sd": attr.string_dict(),
        "sld": attr.string_list_dict(),
        "lab": attr.label(allow_files = True),
        "labs": attr.label_list(allow_files = True),
        "lkd": attr.label_keyed_string_dict(allow_files = True),
        "none": attr.label(),
        "one": attr.label(allow_single_file = [".txt"]),
        "out": attr.output(),
        "sdl": attr.label_list_dict(allow_files = True),
    },
)
