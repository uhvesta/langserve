# macro(): its arguments.
def _impl(*args):
    return []

m = macro(_impl, attrs = ["a"])  # ERROR bad definition
x = 1
