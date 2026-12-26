# Symbolic macros: no package inspection.
def _impl(name, visibility):
    native.existing_rules()  # ERROR existing_rules in symbolic macro

m = macro(implementation = _impl)
