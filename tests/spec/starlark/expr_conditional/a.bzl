# Conditional expressions: the two sides may have different types.
def f(flag):
    a = 1 if flag else "one"
#   ^ type: int
    b = 1 if not flag else "one"
#   ^ type: string
    c = None if flag else fail("unused")
#   ^ type: NoneType
    d = [] if flag else {} if flag else ()
#   ^ type: list
    e = (lambda: 1) if flag else len
#   ^ type: function
    return a, b, c, d, e
