# macro(): its arguments.
def _impl(*args):
    return []

m = macro(_impl, attrs = {"_x": attr.string()})  # ERROR bad definition
x = 1
