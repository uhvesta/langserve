# Load visibility: visibility() is only for module initialization.
def _late():
    visibility("public")  # ERROR must be at top level

_late()

def f():
    pass
