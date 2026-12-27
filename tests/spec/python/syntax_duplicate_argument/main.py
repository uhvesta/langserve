# compound_stmts 8.7: parameter names must be unique
def f(a, *, a): pass  # ERROR! duplicate argument
