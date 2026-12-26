# Symbolic macros: typed attributes, injected name and visibility.
def _impl(name, visibility, srcs, mode, extra, level):
    t = type(name)
    if t != "string":
        fail(t)
    v = visibility
#   ^ type: list
    s = srcs
#   ^ type: select
    m = mode
#   ^ type: select
    e = extra
#   ^ type: Label
    l = level
#   ^ type: int
    native.filegroup(name = name, srcs = srcs, visibility = visibility)
    native.filegroup(name = name + "_extra", srcs = [extra])

mac = macro(
    implementation = _impl,
    attrs = {
        "srcs": attr.label_list(mandatory = True),
        "mode": attr.string(default = "m"),
        "extra": attr.label(configurable = False, default = "//:x.txt"),
        "level": attr.int(configurable = False, default = 2),
    },
)
