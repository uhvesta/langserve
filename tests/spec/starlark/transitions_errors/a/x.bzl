# Transitions: writing a setting that outputs does not list.
def _t(settings, attr):  # ERROR undeclared setting written
    return {"//command_line_option:compilation_mode": "opt"}

t = transition(implementation = _t, inputs = [], outputs = [])

def _impl(ctx):
    return []

r = rule(implementation = _impl, cfg = t)
