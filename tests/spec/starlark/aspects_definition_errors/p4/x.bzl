# aspect(): argument types and attribute rules.
def _impl(*args):
    return []

a = aspect(_impl, attrs = {"x": 1})  # ERROR bad definition
x = 1
