# macro(): its arguments.
def _impl(*args):
    return []

m = macro(implementation = 1)  # ERROR bad definition
x = 1
