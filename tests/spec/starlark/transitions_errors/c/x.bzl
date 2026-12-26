# Transitions: a setting that is not written as a label.
def _t(settings, attr):
    return {}

t = transition(implementation = _t, inputs = ["compilation_mode"], outputs = [])  # ERROR invalid setting name
