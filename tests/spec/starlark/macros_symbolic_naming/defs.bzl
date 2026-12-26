# Symbolic macros: one that declares a badly named target and one that follows the rule.
def _bad(name, visibility):
    native.filegroup(name = "other")

def _good(name, visibility):
    native.filegroup(name = name, visibility = visibility)
    native.filegroup(name = name + "-dash", visibility = visibility)
    native.filegroup(name = name + ".dot", visibility = visibility)
    native.filegroup(name = name + "_under", visibility = visibility)

def _hidden(name, visibility):
    native.filegroup(name = name)

bad = macro(implementation = _bad)
good = macro(implementation = _good)
hidden = macro(implementation = _hidden)
