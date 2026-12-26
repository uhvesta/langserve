# aspect(): argument types and attribute rules.
def _impl(*args):
    return []

a = aspect(_impl, provides = "x")  # ERROR bad definition
x = 1
