# compound_stmts 8.4: a bare except must be last
try:
    pass
except:  # ERROR! default except must be last
    pass
except ValueError:
    pass
