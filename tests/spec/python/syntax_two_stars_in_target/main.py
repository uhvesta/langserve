# simple_stmts 7.2: at most one starred target in a list
a, *b, c = range(5)
d, *e, *f = range(5)  # ERROR! two starred expressions
