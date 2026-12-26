# aspect(): argument types and attribute rules.
def _impl(*args):
    return []

P = provider()
a = aspect(_impl, requires = [P])  # ERROR bad definition
x = 1
