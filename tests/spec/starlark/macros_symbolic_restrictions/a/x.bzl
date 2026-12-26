# Symbolic macros: no glob.
def _impl(name, visibility):
    native.glob(["*"])  # ERROR glob in symbolic macro

m = macro(implementation = _impl)
