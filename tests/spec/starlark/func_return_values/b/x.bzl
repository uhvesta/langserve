# Return statements: None has no + operator.
def _maybe(x):
    if x:
        return 1

def f(x):
    return _maybe(x) + 1  # ERROR None plus int
