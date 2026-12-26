# aspect(): argument types and attribute rules.
def _impl(*args):
    return []

a = aspect(_impl, attrs = {"x": attr.label()})  # ERROR bad definition
x = 1
