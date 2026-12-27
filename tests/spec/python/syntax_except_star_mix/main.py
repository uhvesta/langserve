# compound_stmts 8.4.2 except*: cannot be mixed with except in one try
try:
    pass
except* ValueError:
    pass
except TypeError:  # ERROR! cannot mix except and except*
    pass
