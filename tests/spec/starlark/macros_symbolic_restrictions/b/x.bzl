# Symbolic macros: a macro may not instantiate itself.
def _impl(name, visibility):
    m(name = name + "_again")  # ERROR macro recursion (unlocated: "direct recursive call")

m = macro(implementation = _impl)
