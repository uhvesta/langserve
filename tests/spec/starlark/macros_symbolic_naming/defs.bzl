# Symbolic macros: one that declares a badly named target and one that follows the rule.
def _bad(name, visibility):
    native.filegroup(name = "other")

def _good(name, visibility):
    native.filegroup(name = name)
    native.filegroup(name = name + "-dash")
    native.filegroup(name = name + ".dot")
    native.filegroup(name = name + "_under")

bad = macro(implementation = _bad)
good = macro(implementation = _good)
