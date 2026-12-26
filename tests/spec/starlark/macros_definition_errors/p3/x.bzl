# macro(): its arguments.
def _impl(*args):
    return []

m = macro(_impl, attrs = {"visibility": attr.string()})  # ERROR bad definition
x = 1
