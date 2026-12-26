# Functions: the shared default grows during initialization.
def _collect(x, into = []):
    into.append(x)
    return len(into)

_first = _collect(1)
N = _collect(2)
M = [N]
