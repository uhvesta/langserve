# compound_stmts 8.4.2 except*: the name is an exception group
try:
    pass
except* ValueError as eg:
    eg.exceptions[0]
    for item in eg.exceptions:
        print(item)
    eg.message.upper()
except* TypeError as eg2:
    eg2.nope  # ERROR! no such attribute
