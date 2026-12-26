# select: an implementation only sees the chosen value.
def _impl(ctx):
    v = ctx.attr.s
#   ^ type: string
    w = ctx.attr.l
#   ^ type: list
    x = ctx.attr.i
#   ^ type: int
    y = ctx.attr.d
#   ^ type: dict
    return []

show = rule(implementation = _impl, attrs = {"s": attr.string(), "l": attr.string_list(), "i": attr.int(default = 5), "d": attr.string_dict()})
