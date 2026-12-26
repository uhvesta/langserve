# Functions: types and use of callable values.
def _add(a, b = 0):
    return a + b

def run():
    a = _add
#   ^ type: function
    b = lambda x: x
#   ^ type: function
    c = len
#   ^ type: builtin_function_or_method
    d = "banana".count
#   ^ type: builtin_function_or_method
    e = d("an")
#   ^ type: int
    table = {"add": _add, "len": len}
    f = table["add"](1, b = 2)
#   ^ type: int
    g = [x(3) for x in [lambda v: v, _add]]
    h = repr(b)
#   ^ type: string
    return a, c, e, f, g
