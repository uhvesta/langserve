# Transitions: every declared output must be set.
def _t(settings, attr):  # ERROR declared setting missing
    return {}

t = transition(implementation = _t, inputs = [], outputs = ["//command_line_option:compilation_mode"])

def _impl(ctx):
    return []

r = rule(implementation = _impl, cfg = t)
