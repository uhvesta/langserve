# Build settings: ctx.build_setting_value has the declared type.
Level = provider(fields = ["v"])

def _flag(ctx):
    v = ctx.build_setting_value
#   ^ type: int
    return [Level(v = v)]

flag = rule(implementation = _flag, build_setting = config.int(flag = True))

def _t(settings, attr):
    n = settings["//:level"]
#   ^ type: int
    return {"//:level": n + 1}

bump = transition(implementation = _t, inputs = ["//:level"], outputs = ["//:level"])

def _reader(ctx):
    v = ctx.attr._level[Level].v
#   ^ type: int
    return []

reader = rule(implementation = _reader, cfg = bump, attrs = {"_level": attr.label(default = "//:level")})
