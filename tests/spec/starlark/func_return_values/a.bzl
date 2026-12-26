# Return statements: the type of each form.
def _none(x):
    if x:
        return

def _pair():
    return 1, "a"

def _falls():
    pass

def run():
    a = _none(True)
#   ^ type: NoneType
    b = _none(False)
#   ^ type: NoneType
    c = _pair()
#   ^ type: tuple
    d, e = _pair()
#   ^ type: int
    f = e
#   ^ type: string
    g = _falls()
#   ^ type: NoneType
    return a, b, c, d, f, g
