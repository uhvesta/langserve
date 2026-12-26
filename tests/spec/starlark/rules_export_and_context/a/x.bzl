# Rules: a rule must be bound to a global before use.
def _impl(ctx):
    return []

_rules = [rule(implementation = _impl)]

def call():
    _rules[0](name = "x")  # ERROR rule not exported
