# compound_stmts 8.2 while: continue in the else clause of the outermost loop has no loop
while False:
    pass
else:
    continue  # ERROR! continue outside loop
