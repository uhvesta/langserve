# aspect(): argument types and attribute rules.
def _impl(*args):
    return []

a = aspect(_impl, attr_aspects = "deps")  # ERROR bad definition
x = 1
