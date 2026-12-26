# Transitions: no change despite a declared output.
def _t(settings, attr):
    return {}

t = transition(implementation = _t, inputs = [], outputs = ["//command_line_option:compilation_mode"])

def _impl(ctx):
    return []

r = rule(implementation = _impl, cfg = t)
