# compound_stmts 8.7: a parameter without default may not follow one with default
def ok(a=1, *, b): pass


def bad(a=1, b): pass  # ERROR! non-default after default
